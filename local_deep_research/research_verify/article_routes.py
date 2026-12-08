"""Full-text locations and document formats used by the agent's paper reader."""

import json
import os
import re
from urllib.parse import parse_qs, quote, urlsplit
from xml.etree import ElementTree

from bs4 import BeautifulSoup

from .source_identity import identity_fields


def pmc_search_url(url):
    """Return (is_search_page, unambiguous identifiers) for PMC search URLs."""
    p = urlsplit(url)
    if (p.hostname, p.path.rstrip("/")) not in {
        ("pmc.ncbi.nlm.nih.gov", ""),
        ("pmc.ncbi.nlm.nih.gov", "/search"),
        ("www.ncbi.nlm.nih.gov", "/pmc"),
        ("www.ncbi.nlm.nih.gov", "/pmc/search"),
        ("ncbi.nlm.nih.gov", "/pmc"),
    }:
        return False, {}
    terms = parse_qs(p.query).get("term", [])
    term = terms[0].strip() if len(terms) == 1 else ""
    if re.fullmatch(r"PMC\d+", term, re.I):
        return True, {"pmcid": term.upper()}
    if re.fullmatch(r"\d+", term):
        return True, {"pmid": term}
    if re.fullmatch(r"10\.\d{4,9}/\S+", term, re.I):
        return True, {"doi": term.lower()}
    return True, {}


def page_kind(page):
    soup = BeautifulSoup(page, "html.parser")
    heading = " ".join(
        e.get_text(" ", strip=True).lower() for e in soup.select("title,h1,h2")
    )
    if any(
        s in heading
        for s in (
            "just a moment",
            "performing security verification",
            "checking your browser",
            "verify you are human",
            "access denied",
            "recaptcha",
            "there was a problem providing the content",
        )
    ):
        return "access_challenge"
    if soup.select_one(
        'script[src*="/challenge-platform/"],iframe[src*="challenges.cloudflare.com"]'
    ):
        return "access_challenge"
    if (
        "redirecting" in heading
        or soup.select_one('meta[http-equiv="refresh" i]')
        or (
            soup.find("script")
            and any(
                s in soup.get_text(" ", strip=True).lower()
                for s in ("enable javascript", "requires javascript")
            )
        )
        or (
            soup.find("script")
            and soup.select_one("#root:empty,#app:empty,#__next:empty")
        )
    ):
        return "dynamic_page"
    return "html"


def open_locations(client, doi):
    """Resolve a DOI to versioned locations. Use an actual contact if configured."""
    key = quote(doi, safe="/")
    email = os.environ.get("UNPAYWALL_EMAIL")
    providers = [
        (
            "openalex",
            "https://api.openalex.org/works/https://doi.org/" + key,
            {"select": "doi,locations,abstract_inverted_index"},
        )
    ]
    if email:
        providers.insert(
            0, ("unpaywall", "https://api.unpaywall.org/v2/" + key, {"email": email})
        )
    for provider, endpoint, params in providers:
        try:
            data = json.loads(client.read(endpoint, params=params))
            if (
                not isinstance(data, dict)
                or identity_fields({"doi": data.get("doi")}).get("doi") != doi
            ):
                continue
            index = data.get("abstract_inverted_index") if provider == "openalex" else None
            if isinstance(index, dict) and index and all(
                isinstance(positions, list)
                and all(type(position) is int for position in positions)
                for positions in index.values()
            ):
                words = sorted(
                    (position, word)
                    for word, positions in index.items()
                    for position in positions
                )
                if words and all(position == expected for expected, (position, _) in enumerate(words)):
                    client._openalex_abstract = {
                        "text": " ".join(word for _, word in words),
                        "url": endpoint,
                    }
            for row in (
                data.get("oa_locations" if provider == "unpaywall" else "locations")
                or []
            ):
                if provider == "openalex" and not row.get("is_oa"):
                    continue
                version = row.get("version") or "unknown"
                for field in (
                    "url_for_pdf",
                    "pdf_url",
                    "url_for_landing_page",
                    "landing_page_url",
                ):
                    url = row.get(field)
                    if not url:
                        continue
                    location = urlsplit(url)
                    if location.scheme == "http" and location.netloc.casefold() == "hdl.handle.net":
                        # Older catalogue records still use the Handle resolver's
                        # HTTP address. Resolve the same handle through CNRI's HTTPS endpoint.
                        location = location._replace(scheme="https")
                        url = location.geturl()
                    if location.scheme == "https":
                        yield url, version, field in ("url_for_pdf", "pdf_url")
        except (OSError, ValueError):
            continue


def elsevier_body(client, doi):
    api_key = os.environ.get("ELSEVIER_API_KEY")
    if not api_key:
        client.events.append(
            {"provider": "elsevier", "status": "api_key_not_configured"}
        )
        return None
    url = "https://api.elsevier.com/content/article/doi/" + quote(doi, safe="/")
    raw = client.read_bytes(
        url,
        params={"view": "FULL", "httpAccept": "text/xml"},
        headers={"X-ELS-APIKey": api_key},
        limit=8_000_000,
    )
    root = ElementTree.fromstring(raw)
    metadata = root.find(".//{*}coredata")
    actual = metadata.findtext("{*}doi") if metadata is not None else None
    if identity_fields({"doi": actual}).get("doi") != doi:
        return None
    body = root.find(".//{*}originalText//{*}body")
    if body is None:
        return None
    passages = [
        "".join(e.itertext()).strip()
        for e in body.iter()
        if e.tag.rsplit("}", 1)[-1] in {"para", "section-title", "simple-para"}
    ]
    text = "\n\n".join(filter(None, passages))
    if text:
        return {
            "body": text[:500_000],
            "url": url,
            "status": "retrieved_publisher_text",
            "version": "publishedVersion",
        }


def pdf_body(raw, *, first_page_matches=None):
    if not raw.startswith(b"%PDF-"):
        return None
    from collections import Counter
    from contextlib import ExitStack
    from io import BytesIO
    from pypdf import PdfReader
    from pypdf.errors import PyPdfError

    def mark_references(text, page, destinations, joined_numbers):
        links = []
        for annotation in page.annots:
            data = annotation["data"]
            if getattr(data.get("Subtype"), "name", None) != "Link":
                continue
            action = data.get("A") or {}
            target = data.get("Dest")
            if target is None and getattr(action.get("S"), "name", None) == "GoTo":
                target = action.get("D")
            if isinstance(target, bytes):
                encoding = "utf-16" if target.startswith((b"\xff\xfe", b"\xfe\xff")) else "ascii"
                target = target.decode(encoding, errors="replace")
            if isinstance(target, str) and (number := destinations.get(target)) in joined_numbers:
                links.append((annotation, number))
        if not links:
            return text

        words = page.extract_words(return_chars=True)
        occurrences = Counter(word["text"] for word in words)
        for word in words:
            token = word["text"]
            if occurrences[token] != 1:
                continue
            for link, number in links:
                if (word["x1"] <= link["x0"] or word["x0"] >= link["x1"]
                        or word["bottom"] <= link["top"] or word["top"] >= link["bottom"]):
                    continue
                glyphs = word["chars"]
                inside = [i for i, char in enumerate(glyphs)
                          if link["x0"] <= (char["x0"] + char["x1"]) / 2 <= link["x1"]
                          and link["top"] <= (char["top"] + char["bottom"]) / 2 <= link["bottom"]]
                if not inside or inside[0] == 0:
                    continue
                start, stop = inside[0], inside[-1] + 1
                if ("".join(char["text"] for char in glyphs) != token or inside != list(range(start, stop))
                        or token[start:stop] != number or not token[start - 1].isalpha()
                        or (stop < len(token) and token[stop].isalnum())):
                    continue
                pattern = re.compile(r"(?<!\w)" + re.escape(token) + r"(?!\w)")
                if len(pattern.findall(text)) == 1:
                    replacement = f"{token[:start]} [article-ref:{number}]{token[stop:]}"
                    text = pattern.sub(lambda _: replacement, text)
                    break
        return text

    try:
        document = PdfReader(BytesIO(raw))
        parts, size = [], 0
        with ExitStack() as resources:
            layout = None
            destinations = None
            for index, page in enumerate(document.pages):
                text = page.extract_text() or ""
                if index == 0 and first_page_matches is not None and not first_page_matches(text):
                    return None
                if page.get("/Annots"):
                    joined_numbers = set(re.findall(r"(?<=[^\W\d_])[0-9]+(?![^\W_])", text))
                    if joined_numbers:
                        try:
                            if destinations is None:
                                destinations = {}
                                reference = re.compile(r"(?:^bib|^bm_CR|\.ref)0*([1-9][0-9]*)$", re.I)
                                destinations = {name: match[1] for name in document.named_destinations
                                                if (match := reference.search(name))}
                            if joined_numbers.intersection(destinations.values()):
                                if layout is None:
                                    import pdfplumber

                                    layout = resources.enter_context(pdfplumber.open(BytesIO(raw)))
                                text = mark_references(text, layout.pages[index], destinations, joined_numbers)
                        except Exception:
                            # Link geometry is optional. Keep the text if it cannot be resolved.
                            pass
                parts.append(text)
                size += len(text)
                if size >= 500_000:
                    break
        return "\n\n".join(parts).strip()[:500_000] or None
    except (OSError, ValueError, PyPdfError):
        return None
