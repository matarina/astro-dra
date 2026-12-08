"""Exact article identity checks for PubMed/PMC downloads."""
import re
import hashlib
import json
import xml.etree.ElementTree as ET
from datetime import datetime
from urllib.parse import urlparse
from .retrieval import xml_text
from .textutil import publication_date_bounds


def academic_url_ids(url):
    """Identify supported article URLs by host and path, never by query text."""
    parsed = urlparse(url)
    host, path = (parsed.hostname or "").lower(), parsed.path
    if host in {"pubmed.ncbi.nlm.nih.gov", "www.ncbi.nlm.nih.gov", "ncbi.nlm.nih.gov"}:
        match = re.fullmatch(r"/(?:pubmed/)?(\d+)/?", path)
        if match:
            return match[1], None
    if host in {"www.ncbi.nlm.nih.gov", "ncbi.nlm.nih.gov", "pmc.ncbi.nlm.nih.gov"}:
        match = re.match(r"/(?:pmc/)?articles/(PMC\d+)(?:/|$)", path, re.I)
        if match:
            return None, match[1].upper()
    if host == "europepmc.org" or host.endswith(".europepmc.org"):
        match = re.fullmatch(r"/article/MED/(\d+)/?", path, re.I)
        if match:
            return match[1], None
        match = re.match(r"/(?:articles?|article/PMC)/(PMC\d+)(?:/|$)", path, re.I)
        if match:
            return None, match[1].upper()
    return None, None


def own_pmc_id(data, pmid):
    """ELink citation relations are not the requested article's full text."""
    for group in data.get("linksets", []):
        ids = group.get("ids") or []
        if ids and str(pmid) not in {str(i) for i in ids}:
            continue
        for link in group.get("linksetdbs", []):
            if link.get("dbto") != "pmc" or link.get("linkname") != "pubmed_pmc":
                continue
            for value in link.get("links", []):
                if re.fullmatch(r"\d+", str(value)):
                    return "PMC" + str(value)
    return None


def europepmc_record(data, pmid=None, pmcid=None):
    """Select the requested article, never the first search result blindly."""
    for record in data.get("resultList", {}).get("result", []):
        if pmid and not (record.get("source") == "MED" and str(record.get("id")) == str(pmid)):
            continue
        if pmcid and str(record.get("pmcid", "")).upper() != str(pmcid).upper():
            continue
        return record
    return None


def _doi(value):
    return re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "", str(value or "").strip(), flags=re.I).casefold()


def _article_root(xml):
    root = ET.fromstring(xml)
    if root.tag.rsplit("}", 1)[-1] == "pmc-articleset":
        articles = [child for child in root if child.tag.rsplit("}", 1)[-1] == "article"]
        return articles[0] if len(articles) == 1 else None
    return root


def _matched_article(xml, record, pmid):
    root = _article_root(xml)
    if root is None:
        return None, None, {}
    local = lambda element: element.tag.rsplit("}", 1)[-1]
    meta = root.find("{*}front/{*}article-meta") if local(root) == "article" else None
    if meta is None:
        return None, None, {}
    ids = {e.get("pub-id-type"): "".join(e.itertext()).strip()
           for e in meta if local(e) == "article-id"}
    expected = {"pmid": str(pmid or ""), "pmc": str(record.get("pmcid") or ""),
                "doi": _doi(record.get("doi"))}
    found = {"pmid": ids.get("pmid", ""), "pmc": ids.get("pmc") or ids.get("pmcid", ""),
             "doi": _doi(ids.get("doi"))}
    normalize = lambda name, value: value.upper().removeprefix("PMC") if name == "pmc" else value
    matches = []
    for name, value in expected.items():
        if value and found[name]:
            matches.append(normalize(name, value) == normalize(name, found[name]))
    if not matches or not all(matches):
        return None, None, {}
    from .source_identity import identity_fields
    pmc_number = normalize("pmc", found["pmc"])
    identifiers = identity_fields({"doi": found["doi"], "pmid": found["pmid"],
                                   "pmcid": "PMC" + pmc_number if pmc_number else ""})
    return root, meta, identifiers


def article_abstract(xml, record, pmid=None, *, metadata=None):
    """Read original-language JATS abstracts from the matched article only."""
    root, meta, _ = _matched_article(xml, record, pmid)
    if meta is None:
        return None
    if metadata is not None:
        metadata["article_type"] = root.get("article-type")
    texts = [xml_text(node).strip() for node in meta if node.tag.rsplit("}", 1)[-1] == "abstract"]
    return "\n\n".join(filter(None, texts)) or None


def _archive_supplements(root, meta, pmcid):
    pmcid = str(pmcid or "").upper()
    version = next((node.text or "" for node in meta.findall("{*}article-id")
                    if node.get("pub-id-type") == "pmcid-ver"), "")
    if not re.fullmatch(r"PMC[0-9]+", pmcid) or not re.fullmatch(re.escape(pmcid) + r"\.[0-9]+", version):
        return None

    def files_and_captions(node):
        tag = node.tag.rsplit("}", 1)[-1]
        if tag in {"sub-article", "response", "ref-list"}:
            return
        if tag == "supplementary-material":
            caption = " ".join(xml_text(child).strip() for child in node
                               if child.tag.rsplit("}", 1)[-1] in {"label", "caption"})
            caption = " ".join(caption.split())
            for media in node.findall(".//{*}media"):
                name = media.get("{http://www.w3.org/1999/xlink}href", "")
                if re.fullmatch(r"[\w.-]+", name):
                    yield name, caption
        else:
            for child in node:
                yield from files_and_captions(child)

    captions = dict(files_and_captions(root))
    if not captions:
        return None
    return {"version": version, "files": list(captions),
            "captions": {name: caption for name, caption in captions.items() if caption}}


def article_text(xml, record, pmid=None, *, require_body=False, include_graphic_refs=False, section_spans=None, reference_lookup=None, metadata=None):
    """Read own-article text; full-text callers must require an actual body.

    A PMC identifier can resolve to embargoed front matter and abstracts only.
    Identity agreement does not establish that the article body was supplied.
    """
    if include_graphic_refs and require_body:
        # An emitted bookkeeping marker cannot manufacture a textual body.
        if article_text(xml, record, pmid, require_body=True) is None:
            return None
    root, meta, identifiers = _matched_article(xml, record, pmid)
    if root is None:
        return None
    local = lambda element: element.tag.rsplit("}", 1)[-1]
    # Exclude affiliations, funding and the reference list before any excerpt
    # budget is applied. Preserve paragraph and section boundaries for retrieval.
    def paragraphs(node):
        if include_graphic_refs and local(node) == 'fig':
            parts = [text for child in node for text in paragraphs(child)]
            assets = _graphic_assets(node)
            if assets:
                parts.append('FIGURE ASSETS NOT INSPECTED OR TRANSCRIBED: ' + json.dumps(
                    {'figure_id': node.get('id'), 'assets': assets}, ensure_ascii=False))
            return parts
        if local(node) in {"article-title", "title", "p", "table-wrap", "caption"}:
            text = xml_text(node).strip()
            parts = [text] if text else []
            # Some JATS publishers nest a whole fig inside p. The legacy text
            # parser intentionally flattens that p, so retain its bytes and add
            # the nested locators separately rather than silently skipping them.
            if include_graphic_refs:
                for figure in node.iter():
                    if local(figure) == 'fig' and _graphic_assets(figure):
                        parts.append('FIGURE ASSETS NOT INSPECTED OR TRANSCRIBED: ' + json.dumps(
                            {'figure_id': figure.get('id'), 'assets': _graphic_assets(figure)}, ensure_ascii=False))
            return parts
        if not len(node):
            text = " ".join(xml_text(node).split())
            return [text] if text else []
        return [text for child in node for text in paragraphs(child)]

    title = next((e for e in meta.iter() if local(e) == "article-title"), None)
    if metadata is not None:
        metadata["identifiers"] = identifiers
        own_title = meta.find("{*}title-group/{*}article-title")
        if own_title is not None and (value := xml_text(own_title).strip()):
            metadata["title"] = value.replace("\n", " ")
        if article_type := root.get("article-type"):
            metadata["article_type"] = article_type
        journal = root.find("{*}front/{*}journal-meta/{*}journal-title-group/{*}journal-title")
        if journal is not None and (value := xml_text(journal).strip()):
            metadata["journal"] = " ".join(value.split())
        dates = {"pubdate": set(), "epubdate": set(), "collection": set()}
        for published in meta.findall("{*}pub-date"):
            legacy = published.get("pub-type", "")
            event = published.get("date-type")
            if event not in (None, "pub", "epub", "ppub"):
                continue
            if event is None and legacy not in {"epub", "ppub", "epub-ppub", "collection"}:
                continue
            value = published.get("iso-8601-date", "").strip()
            if not value:
                year, month, day = (published.findtext(f"{{*}}{part}", "").strip()
                                    for part in ("year", "month", "day"))
                if not year or (day and not month):
                    continue
                value = "-".join([year, *(part.zfill(2) for part in (month, day) if part)])
            elif "T" in value:
                try:
                    value = datetime.fromisoformat(value).date().isoformat()
                except ValueError:
                    continue
            if (not re.fullmatch(r"[0-9]{4}(?:-[0-9]{2}(?:-[0-9]{2})?)?", value)
                    or not publication_date_bounds({"pubdate": value})):
                continue
            if legacy == "collection":
                dates["collection"].add(value)
            elif (legacy in {"epub", "epub-ppub"} or event == "epub"
                  or published.get("publication-format") in {"electronic", "epub"}):
                dates["epubdate"].add(value)
            else:
                dates["pubdate"].add(value)
        if len(dates["epubdate"]) == 1:
            metadata["epubdate"], = dates["epubdate"]
        if len(dates["pubdate"]) == 1:
            metadata["pubdate"], = dates["pubdate"]
        elif not dates["pubdate"]:
            if "epubdate" in metadata:
                metadata["pubdate"] = metadata["epubdate"]
            elif not dates["epubdate"] and len(dates["collection"]) == 1:
                metadata["pubdate"], = dates["collection"]
        if attachments := _archive_supplements(root, meta, record.get("pmcid")):
            metadata["archive_supplements"] = attachments
    abstracts = [e for e in meta if local(e) == "abstract"]
    body = next((e for e in root if local(e) == "body"), None)
    parts = paragraphs(title) if title is not None else []
    for abstract in abstracts:
        parts.extend(["Abstract", *paragraphs(abstract)])
    prefix_count = len(parts)
    cursor = sum(len(part) + 2 for part in parts)
    spans = []

    def append_body(node, path):
        nonlocal cursor
        tag = local(node)
        if tag in {"sec", "notes"}:
            heading = node.find("{*}title")
            if heading is not None and (name := xml_text(heading).strip()):
                path = (*path, name)
        if (not len(node) or tag in {"article-title", "title", "p", "table-wrap", "caption"}
                or (include_graphic_refs and tag == "fig")):
            for part in paragraphs(node):
                end = cursor + len(part)
                if path:
                    if spans and spans[-1]["path"] == path and spans[-1]["end"] + 2 == cursor:
                        spans[-1]["end"] = end
                    else:
                        spans.append({"start": cursor, "end": end, "path": path})
                parts.append(part)
                cursor = end + 2
        else:
            for child in node:
                append_body(child, path)

    if body is not None:
        if section_spans is None:
            parts.extend(paragraphs(body))
        else:
            append_body(body, ())
    if require_body and not any(part.strip() for part in parts[prefix_count:]):
        return None
    back = next((e for e in root if local(e) == "back"), None)
    if metadata is not None:
        links = {}
        remaining = 4094  # Leave space for the JSON list brackets.
        for part in (body, back):
            if part is None:
                continue
            for section in part.iter():
                if local(section) not in {"sec", "notes"}:
                    continue
                section_type = (section.get("sec-type") or section.get("notes-type") or "").casefold()
                heading = " ".join(section.findtext("{*}title", "").split()).casefold().rstrip(".")
                if section_type not in {"data-availability", "data-and-code-availability"} and heading not in {
                    "data availability", "data availability statement", "data and code availability",
                    "data, materials, and software availability",
                }:
                    continue
                for element in section.findall(".//{*}ext-link"):
                    url = element.get("{http://www.w3.org/1999/xlink}href", "").strip()
                    if url in links:
                        continue
                    try:
                        parsed = urlparse(url)
                    except ValueError:
                        continue
                    if parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.username is not None:
                        continue
                    label = " ".join("".join(element.itertext()).split())
                    record = {"label": label or url, "url": url}
                    length = len(json.dumps(record, ensure_ascii=False)) + 2
                    if length <= remaining:
                        links[url] = record
                        remaining -= length
        if links:
            metadata["author_data_links"] = list(links.values())
    if reference_lookup is not None and body is not None:
        reference_lookup.update(_cited_references(body, back))
    if back is not None:
        for node in back:
            note_type = node.get("notes-type", "").casefold() if local(node) == "notes" else ""
            availability = body is not None and note_type in {"data-availability", "code-availability"}
            if local(node) in {"app-group", "sec", "supplementary-material"} or note_type == "coi-statement" or availability:
                if section_spans is None:
                    parts.extend(paragraphs(node))
                else:
                    append_body(node, ())
    if section_spans is not None:
        section_spans.extend(spans)
    return "\n\n".join(parts) or None


def _cited_references(body, back):
    """Resolve visible JATS cross-reference labels within this article only."""
    targets, refs = {}, {}

    def collect(node, *, in_body):
        tag = node.tag.rsplit("}", 1)[-1]
        if tag in {"sub-article", "response"}:
            return
        if tag == "ref-list":
            for ref in node.findall("{*}ref"):
                if key := ref.get("id"):
                    refs[key] = None if key in refs else ref
            for nested in node.findall("{*}ref-list"):
                collect(nested, in_body=False)
            return
        if in_body and tag == "xref" and node.get("ref-type") == "bibr":
            label = "".join(node.itertext()).strip()
            if label:
                targets.setdefault(label, set()).update((node.get("rid") or "").split() or [""])
        for child in node:
            collect(child, in_body=in_body)

    collect(body, in_body=True)
    if back is not None:
        collect(back, in_body=False)
    result = {}
    for label, ids in targets.items():
        if len(ids) != 1:
            continue
        node = refs.get(next(iter(ids)))
        if node is None:
            continue
        locators = []
        for element in node.iter():
            kind = element.get("pub-id-type") or element.get("ext-link-type")
            value = (element.get("{http://www.w3.org/1999/xlink}href") or element.text or "").strip()
            if kind == "pmid" and re.fullmatch(r"[0-9]+", value):
                locators.append("PMID " + value)
            elif kind == "doi" and re.fullmatch(r"10\.\d{4,9}/\S+", _doi(value)):
                locators.append("DOI " + _doi(value))
        if locators:
            result[label] = ", ".join(dict.fromkeys(locators))
    return result


def reference_locators(text, references, *, limit=6):
    """Return one lookup identifier per visible, unambiguous reference."""
    if not references:
        return []
    # JATS can put the superscript inside the bibliographic xref. Its
    # bibliography key is the visible label, including in archived passages.
    text = re.sub(r"\[article-ref:[ \t]*\[superscript:([^\[\]\n]+)\][ \t]*\]",
                  r"[article-ref:\1]", text)
    labels = dict.fromkeys(re.findall(r"\[article-ref:([^\]\n]+)\]", text))
    leads = {}
    for label in labels:
        if label not in references or re.fullmatch(r"\d+\s*[-–—−]\s*\d+", label):
            continue
        locators = references[label].split(", ")
        # A publisher may supply a correction DOI alongside the original PMID.
        # Use the exact PubMed lookup when available and keep the supplied DOI
        # in the source metadata for provenance.
        choices = [locator for locator in locators if locator.startswith("PMID ")] or locators
        if len(choices) == 1:
            leads.setdefault(choices[0], label)
    return [f"{label} → {locator}" for locator, label in leads.items()][:limit]


def reference_navigation(text, references):
    rows = reference_locators(text, references)
    if not rows:
        return ""
    return ("\nPaper's own bibliography (lookup leads only). Fetch the cited work separately "
            "for details it supplies about reused data or methods.\n" + "\n".join(rows))


def sectioned_passages(source):
    """Label stored passages only when their URL and offsets still match the body."""
    passages = source.get("_evidence_passages")
    spans = source.get("_body_sections") or []
    body = source.get("fetched_content")
    if not passages or not spans or not isinstance(body, str):
        return passages
    result = []
    for passage in passages:
        start, end = passage["start"], passage["end"]
        if (passage.get("url") == source.get("_body_url")
                and body[start:end] == passage.get("text")):
            overlaps = [
                f"{max(start, span['start'])}–{min(end, span['end'])}: " + " / ".join(span["path"])
                for span in spans if span["start"] < end and span["end"] > start
            ]
            if overlaps:
                passage = dict(passage, section_context="Article section for the cited character ranges: "
                               + "; ".join(overlaps) + ".")
        result.append(passage)
    return result


def _graphic_assets(figure):
    """Keep original JATS locators; never synthesize or fetch an image URL."""
    assets = []
    for node in figure.iter():
        if node.tag.rsplit('}', 1)[-1] != 'graphic':
            continue
        href = node.get('{http://www.w3.org/1999/xlink}href') or node.get('href')
        if href:
            assets.append(dict(href=href, content_type=node.get('content-type', 'unknown')))
    return assets


def article_graphics(xml, record, pmid=None):
    """Index own-body JATS figure links and explicit cross references.

    Captions and reference paragraphs are text, not the content of the image.
    This index performs no visual reading, model call, retrieval or entailment.
    Every asset locator remains exactly as supplied, possibly relative.
    """
    if article_text(xml, record, pmid, require_body=True) is None:
        return None
    root = _article_root(xml)
    if root is None:
        return None
    local = lambda node: node.tag.rsplit('}', 1)[-1]
    meta = next(node for node in root.iter() if local(node) == 'article-meta')
    own_ids = {node.get('pub-id-type'): ''.join(node.itertext()).strip()
               for node in meta if local(node) == 'article-id'}
    body = next((node for node in root if local(node) == 'body'), None)
    parents = {child: parent for parent in body.iter() for child in parent}
    def path(node):
        titles = []
        while node in parents:
            node = parents[node]
            if local(node) == 'sec':
                title = next((child for child in node if local(child) == 'title'), None)
                if title is not None:
                    titles.append(xml_text(title).strip())
        return list(reversed(titles))
    figures = []
    by_id = {}
    for node in body.iter():
        if local(node) != 'fig':
            continue
        figure_id = node.get('id')
        # Missing/duplicate IDs cannot bind an xref unambiguously.
        if not figure_id or figure_id in by_id:
            return None
        label = next((child for child in node if local(child) == 'label'), None)
        caption = next((child for child in node if local(child) == 'caption'), None)
        row = dict(figure_id=figure_id, label=xml_text(label).strip() if label is not None else '',
                   caption=xml_text(caption).strip() if caption is not None else '',
                   section_path=path(node), assets=_graphic_assets(node), references=[],
                   visual_content_status='not_inspected_or_transcribed')
        figures.append(row)
        by_id[figure_id] = row
    unresolved = []
    for ordinal, node in enumerate(n for n in body.iter() if local(n) == 'p'):
        targets = []
        for ref in node.iter():
            if local(ref) == 'xref' and ref.get('ref-type') == 'fig':
                targets.extend((ref.get('rid') or '').split())
        for target in dict.fromkeys(targets):
            entry = dict(paragraph_ordinal=ordinal, section_path=path(node),
                         text=xml_text(node).strip())
            if target in by_id:
                by_id[target]['references'].append(entry)
            else:
                unresolved.append(dict(figure_id=target, **entry))
    raw = xml.encode() if isinstance(xml, str) else xml
    return dict(xml_sha256=hashlib.sha256(raw).hexdigest(), own_article_ids=own_ids, figures=figures,
                unresolved_references=unresolved, semantic_verification='not_performed',
                visual_content_status='not_inspected_or_transcribed')



def publisher_article_ids(page, *, article_metadata=None):
    """Read article identifiers and publisher links from bibliographic metadata."""
    from html.parser import HTMLParser
    from .source_identity import identity_fields

    class Metadata(HTMLParser):
        def __init__(self):
            super().__init__()
            self.ids, self.links = {}, []
            self.in_head = False

        def handle_starttag(self, tag, attrs):
            attrs = dict(attrs)
            if tag == "head":
                self.in_head = True
            if tag == "meta":
                name = attrs.get("name", "").lower()
                if name in {"citation_doi", "citation_pmid", "citation_pmcid"}:
                    self.ids[name.removeprefix("citation_")] = attrs.get("content")
                if name == "citation_title" and article_metadata is not None and self.in_head:
                    title = " ".join((attrs.get("content") or "").split())
                    if title:
                        article_metadata.setdefault("title", title)
                if name == "citation_fulltext_html_url" and attrs.get("content"):
                    self.links.append(attrs["content"])
            elif tag == "link" and attrs.get("rel") == "canonical":
                pmid, pmcid = academic_url_ids(attrs.get("href", ""))
                if pmid:
                    self.ids.setdefault("pmid", pmid)
                if pmcid:
                    self.ids.setdefault("pmcid", pmcid)
            elif tag == "a" and "link-item" in attrs.get("class", "").split():
                href = attrs.get("href", "")
                if href.startswith("https://"):
                    self.links.append(href)

        def handle_endtag(self, tag):
            if tag == "head":
                self.in_head = False

    metadata = Metadata()
    metadata.feed(page)
    return identity_fields(metadata.ids), metadata.links


def nature_article_metadata(page, requested_url, final_url):
    """Read the DOI and title declared by the same Nature article landing page."""
    from bs4 import BeautifulSoup, SoupStrainer
    from urllib.parse import urljoin, urlsplit

    from .publisher_identity import nature_article_slug
    from .source_identity import url_identifiers
    from .textutil import extract_doi

    slug = nature_article_slug(requested_url)
    if not slug or slug != nature_article_slug(final_url) or urlsplit(final_url).scheme != "https":
        return {}
    head = BeautifulSoup(page, "html.parser", parse_only=SoupStrainer("head"))
    declared = {extract_doi(node["content"])
                for node in head.select('meta[name="citation_doi"][content]')}
    metadata = {}
    identifiers, _ = publisher_article_ids(str(head), article_metadata=metadata)
    doi = identifiers.get("doi")
    if not doi or declared != {doi} or not metadata.get("title"):
        return {}
    if not url_identifiers(final_url, declared_doi=doi):
        # Older article slugs can differ from the DOI suffix. Require the
        # publisher's own canonical link to identify the retrieved landing page.
        canonical = {nature_article_slug(urljoin(final_url, node["href"]))
                     for node in head.select('link[rel~="canonical"][href]')}
        if canonical != {slug}:
            return {}
    return {**metadata, **identifiers}


def publisher_byline(page, url, known):
    """Retain ordered contributor fields from the matching article's HTML head."""
    from bs4 import BeautifulSoup, SoupStrainer

    head = BeautifulSoup(page, "html.parser", parse_only=SoupStrainer("head"))
    ids, _ = publisher_article_ids(str(head))
    shared = known.keys() & ids.keys()
    if not shared or any(known[key] != ids[key] for key in shared):
        return None
    fields = []
    for tag in head.find_all("meta", attrs={"name": True, "content": True}):
        name = tag["name"].lower()
        if name in {"citation_author", "citation_author_institution"} and tag["content"].strip():
            fields.append([name, tag["content"].strip()])
    return {"url": url, "fields": fields} if fields else None


def publisher_preview_text(page):
    """Read exposed sections of an explicitly marked publisher subscription preview."""
    if "institution-access-preview" not in page and "c-status-message--info" not in page:
        return None
    from bs4 import BeautifulSoup
    document = BeautifulSoup(page, "html.parser")
    marker = document.select_one('[data-test="institution-access-preview"]')
    if marker is None:
        for note in document.select("article .c-article-body > .c-notes > .c-status-message--info"):
            if "preview of subscription content" in note.get_text(" ", strip=True).casefold():
                marker = note
                break
    article = marker.find_parent("article") if marker else None
    if article is None:
        return None
    # The remaining page can contain other papers' recommendations, a whole
    # bibliography and institutional access options. Keep the article's own
    # visible scientific sections and captions with their headings.
    blocks = article.select('[itemprop="articleBody"], section[data-title="Abstract" i], '
                            'section[data-title="Key points" i], section[data-title="Introduction" i], '
                            'section[data-title="Methods" i], section[data-title="Results" i], '
                            'section[data-title="Discussion" i], section[data-title="Data availability" i], '
                            'section[data-title="Code availability" i], figure')
    for node in article.select('[data-test="article-recommendations"], [data-title="Inline Recommendations" i], '
                               '[role="doc-bibliography"], section[data-title="References" i]'):
        node.decompose()
    selected = {id(block) for block in blocks if block.parent is not None}
    return "\n\n".join(publisher_article_text(str(block)) for block in blocks
                        if id(block) in selected and not any(id(parent) in selected for parent in block.parents))



def publisher_html_view(page, url):
    """Return the article body, separately identified abstract, and full-text links."""
    from bs4 import BeautifulSoup
    from urllib.parse import urljoin, urlsplit

    document = BeautifulSoup(page, "html.parser")
    full = document.select_one(".fulltext-view")
    portal = document.select_one(".rendering_researchoutput_abstractportal")
    if portal and full is None and not document.select_one('[itemprop="articleBody"]'):
        links = []
        for entry in document.select("ul.documents .document"):
            label = entry.get_text(" ", strip=True).casefold()
            link = entry.select_one("a.document-link[href]")
            if not link or not any(v in label for v in ("final published version", "accepted manuscript", "accepted author manuscript")):
                continue
            target = urljoin(url, link["href"])
            origin, dest = urlsplit(url), urlsplit(target)
            if dest.scheme == "https" and dest.netloc == origin.netloc and dest.path.lower().endswith(".pdf"):
                links.append(target)
        return "", portal.get_text(" ", strip=True), links
    preview = document.select_one(".abstract-view")
    article = document.find("article") or document.find("main")
    abstract_selector = ('.abstract, #abstract, [itemprop="abstract"], [role="doc-abstract"], '
                         'section[data-title="Abstract" i], [class*="author-abstract"]')
    abstract = (preview or article or document).select_one(abstract_selector)
    summary = publisher_article_text(str(abstract)) if abstract else ""
    meta = document.select_one('meta[name="citation_abstract"][content]')
    if len(summary) < 100 and meta is not None:
        summary = BeautifulSoup(meta["content"], "html.parser").get_text(" ", strip=True)
    if summary and urlsplit(url).hostname == "pmc.ncbi.nlm.nih.gov":
        archive_body = document.select_one("article section.main-article-body")
        if archive_body is not None:
            sections = [element for element in archive_body.find_all(recursive=False)
                        if "abstract" not in element.get("class", ())]
            if len(sections) == 1 and sections[0].name == "section":
                heading = sections[0].find("h2", recursive=False)
                notice = sections[0].get_text(" ", strip=True).casefold()
                if (heading and heading.get_text(" ", strip=True) == "Full Text Availability"
                        and "do not permit archiving in pmc" in notice):
                    # This archive record contains an abstract and an access notice.
                    # Long bylines can otherwise pass the article text check.
                    preview = archive_body
    generator = document.select_one('meta[name="generator" i][content]')
    if (full is None and document.select_one('[itemprop="articleBody"], article') is None
            and generator and generator["content"].casefold().split()[:1] == ["dspace"]):
        # A DSpace item identifies a publication, but its page is a catalogue
        # record. Follow its declared article file through the PDF identity check.
        declared = document.select_one('meta[name="citation_pdf_url" i][content]')
        links = []
        if declared:
            landing = urlsplit(url)
            target = urlsplit(urljoin(url, declared["content"]))
            if (landing.scheme == "https" and target.scheme == "http"
                    and target.netloc == landing.netloc):
                target = target._replace(scheme="https")
            if target.scheme == "https" and target.netloc == landing.netloc and target.geturl() != url:
                links.append(target._replace(fragment="").geturl())
        dc_abstract = document.select_one('meta[name="dcterms.abstract" i][content]')
        return "", summary or (dc_abstract["content"].strip() if dc_abstract else ""), links
    body = ""
    if full is not None:
        for section in full.select(".ref-list, .references, nav, footer"):
            section.decompose()
        body = publisher_article_text(str(full))
        if len(body) >= 400:
            return body, summary, []
        # A subscription landing page leaves only section labels in its full
        # view stub; what it does expose is the summary.
        node = document.select_one('[class*="author-abstract"], [class*="abstract"]')
        if not summary and node is not None:
            summary = node.get_text(" ", strip=True)
        return ("" if summary else body), (summary or body), []
    if article is None and document.select_one('[itemprop="articleBody"]') is None:
        # A repository index can identify the paper and offer a separate PDF
        # while its own paragraphs contain only file controls and a license.
        from .source_identity import canonical_url

        abstract_url = document.select_one('meta[name="citation_abstract_html_url"][content]')
        dc_abstract = document.select_one('meta[name="dcterms.abstract" i][content]')
        if (abstract_url and dc_abstract and dc_abstract["content"].strip()
                and canonical_url(url) and canonical_url(urljoin(url, abstract_url["content"])) == canonical_url(url)
                and document.select_one('meta[name="citation_pdf_url"][content]')):
            return "", dc_abstract["content"].strip(), []
    if preview is None:
        if abstract is None or article is None:
            return publisher_article_text(page), summary, []
        # A structured abstract can contain its own Methods and Results headings.
        # Check the remaining article for content only after detaching it.
        abstract.extract()
        for element in article.select("nav, footer, header, aside, .references, .ref-list"):
            element.decompose()
        # Navigation and access labels also come as paragraphs; only real
        # article text is worth preferring over the summary.
        if (any(element.get_text(" ", strip=True) for element in article.select("p, table, figcaption"))
                and len(publisher_article_text(str(article))) >= 600):
            return publisher_article_text(page), summary, []

    links = []
    for node in document.select('meta[name="citation_fulltext_html_url"], a[data-trigger="full-text"]'):
        href = node.get("content") or node.get("href")
        if href:
            target = urljoin(url, href)
            if urlsplit(target).scheme == "https" and target != url and target not in links:
                links.append(target)
    # Without a summary the stub's own text is all this view has.
    return ("" if summary else body), (summary or body), links


def publisher_article_text(page):
    """Keep article blocks, captions and whole tables from verified HTML."""
    from bs4 import BeautifulSoup
    from .retrieval import html_text

    document = BeautifulSoup(page, "html.parser")
    article = document.find("article") or document.find("main") or document
    parts = []
    for element in article.find_all(("h1", "h2", "h3", "h4", "p", "table", "figcaption", "caption")):
        if element.find_parent(("table", "figcaption", "p")):
            continue
        if text := html_text(str(element)):
            parts.append(text)
    return "\n\n".join(parts) if parts else html_text(str(article))
