"""Read bounded table evidence from article-linked supplements."""
import json
import re
from collections import Counter
from io import BytesIO
from itertools import islice
from pathlib import PurePosixPath
from urllib.parse import quote, urljoin, urlsplit
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile


_BUCKET = "https://pmc-oa-opendata.s3.amazonaws.com"
_MAX_OBJECT = 3_000_000


class SectionedSupplement(str):
    """Source text with exact boundaries for its worksheets or PDF pages."""

    def __new__(cls, sections, *, ambiguous_cells=()):
        result = super().__new__(cls, "\n\n".join(sections))
        result.ambiguous_cells = frozenset(ambiguous_cells)
        result.section_ranges = []
        start = 0
        for section in sections:
            result.section_ranges.append((start, start + len(section)))
            start += len(section) + 2
        return result


class WorkbookText(SectionedSupplement):
    @property
    def sheet_ranges(self):
        return self.section_ranges


class PdfPages(SectionedSupplement):
    """Page-numbered text extracted from a single supplementary PDF."""

    def __new__(cls, pages):
        result = super().__new__(cls, [text for _, text in pages])
        result.page_ranges = dict(zip((number for number, _ in pages), result.section_ranges))
        return result


def _worksheet_counts(sheet):
    """Count literal labels in complete rectangular rendered worksheet rows."""
    title, *lines = sheet.splitlines()
    if not title.startswith("Worksheet: ") or len(lines) < 3:
        return ""
    cells = [line.split("\t") for line in lines]
    if any(row[0] != f"Row {i}" for i, row in enumerate(cells, 1)):
        return ""
    # Publisher workbooks can put a single-cell title above a complete
    # header row. The title remains in the passage, outside the row count.
    if len(cells) >= 4 and len(cells[0]) == 2 and len(cells[1]) > 2 and all(cells[1][1:]):
        cells = cells[1:]
    headers = cells[0][1:]
    rows = [row[1:] for row in cells[1:]]
    if not headers or len(headers) != len(set(headers)) or any(len(row) > len(headers) for row in rows):
        return ""
    fields = {}
    for col, name in enumerate(headers):
        if not name or len(name) > 64:
            continue
        counts = Counter(row[col] if col < len(row) else "" for row in rows)
        if 2 <= len(counts) <= 8 and len(counts) < len(rows) and all(len(label) <= 64 for label in counts):
            fields[name] = counts
    if not fields:
        return ""
    return (f"Computed from {title} ({len(rows)} rows below the header). Counts are worksheet rows by exact "
            "cell value, not distinct subjects or cross-tabulations. "
            + json.dumps(fields, ensure_ascii=False))


def _worksheet_context(text, passages):
    if not isinstance(text, WorkbookText):
        return passages
    for index, (start, end) in enumerate(text.section_ranges):
        if index in text.ambiguous_cells:
            continue
        for passage in passages:
            if passage["start"] <= start and end <= passage["end"]:
                context = _worksheet_counts(text[start:end])
                if context:
                    previous = passage.get("section_context", "")
                    if len(previous) + len(context) < 3000:
                        passage["section_context"] = (previous + "\n" + context).strip()
    return passages


def supplement_passages(text, question, invoke):
    from .semantic_evidence import PASSAGE_BUDGET, _passage, semantic_passages
    from .structured_output import select_ids

    if not isinstance(text, SectionedSupplement):
        return semantic_passages(text, question, invoke)
    if len(text) <= PASSAGE_BUDGET or (isinstance(text, WorkbookText) and len(text.sheet_ranges) == 1):
        passages, status = semantic_passages(text, question, invoke)
        return _worksheet_context(text, passages), status
    page_selection = isinstance(text, PdfPages)
    if page_selection:
        ranges = text.page_ranges
        previews = {number: " ".join(text[start:end][:1500].split())[:660]
                    for number, (start, end) in ranges.items()}
        prompt = ("Select up to four numbered PDF pages from this paper's supplement for the "
                  "requested extraction. Keep pages needed together to connect case identifiers, "
                  "groups and measurements. Prefer data over contents-page references. "
                  "Rank direct observations and the matching group definitions first. "
                  "Return JSON with selected_source_ids as a list of integer page numbers.\nQuestion: "
                  + question + "\nPage previews: " + json.dumps(previews, ensure_ascii=False))
    else:
        ranges = dict(enumerate(text.section_ranges))
        previews = {i: text[start:end][:660] for i, (start, end) in ranges.items()}
        prompt = ("Select up to two worksheets with original data that answer the research question. "
                  "This workbook belongs to one paper. Select a sheet if it provides evidence for any "
                  "requested field or comparison, including records needed to derive a result. "
                  "Other paper inclusion criteria and the final report are assessed separately. "
                  "Rank the most directly applicable sheet first. Use sheet titles, column labels and "
                  "sample rows as data. Return only JSON with selected_source_ids, or an empty list "
                  "when no sheet applies.\nQuestion: " + question + "\nWorksheets: " +
                  json.dumps(previews, ensure_ascii=False))
    try:
        selected = select_ids(invoke, prompt, previews)[:4 if page_selection else 2]
    except ValueError:
        return semantic_passages(text, question, invoke)
    passages = []
    remaining = PASSAGE_BUDGET
    for index in selected:
        start, end = ranges[index]
        if end - start <= remaining:
            method = "selected_pdf_page" if page_selection else "selected_worksheet"
            passages.append(_passage(text, start, end, question, method))
            remaining -= end - start
        elif not passages:
            windows, _ = semantic_passages(text[start:end], question, invoke)
            for window in windows:
                lo, hi = start + window["start"], start + window["end"]
                passages.append(_passage(text, lo, hi, question, window["method"]))
                remaining -= hi - lo
    if passages:
        return _worksheet_context(text, passages), "screened"
    return semantic_passages(text, question, invoke)


def _workbook_text(raw):
    from openpyxl import load_workbook
    from openpyxl.utils.cell import range_boundaries
    from openpyxl.xml.constants import SHEET_MAIN_NS

    with ZipFile(BytesIO(raw)) as parts:
        if sum(member.file_size for member in parts.infolist()) > 16_000_000:
            return ""
    book = load_workbook(BytesIO(raw), read_only=True, data_only=True, keep_links=False)
    try:
        sheets = book.worksheets[:64]
        sections = []
        ambiguous_cells = set()
        for sheet in sheets:
            remaining = 150_000 // max(1, len(sheets))
            lines = [f"Worksheet: {sheet.title}"]
            # Preserve cell order, including empty columns. Avoid materializing
            # arbitrarily wide sparse worksheets from a public archive.
            cols = min(sheet.max_column or 128, 128)
            if sheet.max_column and sheet.max_column > cols:
                lines.append(f"Only the first {cols} columns are shown.")
            # The streaming worksheet exposes cell values but skips merge metadata.
            # Read the explicit vertical spans without loading the whole workbook.
            vertical_merges = {}
            with sheet._get_source() as source:
                for _, element in ET.iterparse(source):
                    if element.tag == f"{{{SHEET_MAIN_NS}}}mergeCell":
                        col, first_row, last_col, last_row = range_boundaries(element.attrib["ref"])
                        if col == last_col and col and col <= cols and first_row and last_row and first_row < last_row:
                            vertical_merges.setdefault(first_row, {})[col - 1] = last_row
                    element.clear()
            merged_values = {}
            for number, row in enumerate(islice(sheet.iter_rows(max_col=cols, values_only=True), 5001), 1):
                if number == 5001:
                    lines.append("Additional worksheet rows omitted.")
                    break
                values = ["" if v is None else str(v) for v in row]
                if not any(values):
                    continue
                for col, last_row in vertical_merges.get(number, {}).items():
                    merged_values[col] = last_row, values[col]
                for col, (last_row, value) in merged_values.items():
                    if number <= last_row and not values[col]:
                        values[col] = value
                line = f"Row {number}\t" + "\t".join(values).rstrip("\t")
                if len(line) + 1 > remaining:
                    lines.append("Additional worksheet content omitted.")
                    break
                if any("\t" in cell or len(cell.splitlines()) > 1 or "\n" in cell or "\r" in cell for cell in values):
                    ambiguous_cells.add(len(sections))
                lines.append(line)
                remaining -= len(line) + 1
            if len(lines) > 1:
                sections.append("\n".join(lines))
        if len(book.worksheets) > len(sheets):
            sections.append("Additional worksheets omitted.")
        return WorkbookText(sections, ambiguous_cells=ambiguous_cells)
    finally:
        book.close()


def _workbooks(name, data):
    if name.lower().endswith(".xlsx"):
        yield name, data
        return
    with ZipFile(BytesIO(data)) as archive:
        remaining = 8_000_000
        for member in archive.infolist():
            if member.filename.lower().endswith(".xlsx") and member.file_size <= min(_MAX_OBJECT, remaining):
                remaining -= member.file_size
                yield member.filename, archive.read(member)


def pmc_table_supplements(client, pmcid):
    """Use only small tables from one unambiguous version of this PMCID."""
    pmcid = str(pmcid).upper()
    if not pmcid.startswith("PMC") or not pmcid[3:].isascii() or not pmcid[3:].isdigit():
        return
    try:
        client.permit(engine="pubmed")
        listing = ET.fromstring(client.read_bytes(_BUCKET + "/", params={
            "list-type": "2", "prefix": pmcid + ".", "max-keys": "200",
        }, limit=250_000, service="pubmed"))
        if listing.findtext("{*}IsTruncated") != "false":
            return
        files = []
        versions = set()
        for obj in listing.findall("{*}Contents"):
            key = obj.findtext("{*}Key", "")
            folder, sep, name = key.partition("/")
            version = folder.removeprefix(pmcid + ".")
            if not sep or not folder.startswith(pmcid + ".") or not version.isascii() or not version.isdigit():
                continue
            versions.add(version)
            if "/" in name or name in {".", ".."}:
                continue
            if PurePosixPath(name).suffix.lower() in {".xlsx", ".zip"} and 0 < int(obj.findtext("{*}Size", "0")) <= _MAX_OBJECT:
                files.append((key, name))
        if len(versions) != 1:
            return
    except (OSError, ValueError, ET.ParseError):
        return
    for key, name in files:
        if client.remaining < 2:
            break
        url = _BUCKET + "/" + quote(key, safe="/")
        try:
            raw = client.read_bytes(url, limit=_MAX_OBJECT, service="pubmed")
            for member, data in _workbooks(name, raw):
                if text := _workbook_text(data):
                    yield url + "#" + quote(member, safe=""), text
        except (OSError, BadZipFile, ValueError, KeyError, RuntimeError, ET.ParseError):
            continue


def pdf_supplement_text(raw):
    """Keep page numbers and column positions in bounded, searchable PDF text."""
    from pypdf import PdfReader
    from pypdf.errors import PyPdfError

    if not raw.startswith(b"%PDF-"):
        return ""
    try:
        pages = PdfReader(BytesIO(raw)).pages
        count = len(pages)
        if not count:
            return ""
        selected = range(count) if count <= 120 else [i * (count - 1) // 119 for i in range(120)]
        pages_with_text = []
        for i in selected:
            text = (pages[i].extract_text(extraction_mode="layout") or "").strip()
            if not text:
                continue
            if len(text) > 40_000:
                text = text[:20_000] + "\n[Page excerpt boundary]\n" + text[-20_000:]
            pages_with_text.append((i, text))
        per_page = 300_000 // max(1, len(pages_with_text))
        over_budget = sum(len(text) for _, text in pages_with_text) > 300_000
        blocks = []
        for i, text in pages_with_text:
            if over_budget and len(text) > per_page:
                half = per_page // 2
                text = text[:half] + "\n[Page excerpt boundary]\n" + text[-half:]
            blocks.append((i + 1, f"PDF page {i + 1} of {count}\n{text}"))
        return PdfPages(blocks)
    except (OSError, ValueError, PyPdfError):
        return ""


def _word_tables(archive):
    word = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

    def paragraph_text(paragraph):
        return "".join(node.text or "" for node in paragraph.iter(word + "t"))

    entry = archive.getinfo("word/document.xml")
    if entry.file_size > _MAX_OBJECT:
        return ""
    body = ET.fromstring(archive.read(entry)).find(word + "body")
    if body is None or body.find(word + "tbl") is None:
        return ""
    blocks = []
    for node in body:
        if node.tag == word + "p":
            if caption := paragraph_text(node).strip():
                blocks.append(caption)
        elif node.tag == word + "tbl":
            rows = []
            for row in node.findall(word + "tr"):
                before = row.find(f"{word}trPr/{word}gridBefore")
                skipped = int(before.get(word + "val", "0")) if before is not None else 0
                cells = [""] * min(128, max(0, skipped))
                for cell in row.findall(word + "tc"):
                    value = "<br>".join(filter(None, (paragraph_text(p).strip()
                                                       for p in cell.findall(word + "p"))))
                    span = cell.find(f"{word}tcPr/{word}gridSpan")
                    width = int(span.get(word + "val", "1")) if span is not None else 1
                    cells.append(value.replace("|", "\\|"))
                    cells.extend([""] * min(127, max(0, width - 1)))
                if any(cells):
                    rows.append(cells)
            if rows and all(len(row) <= 128 for row in rows):
                width = max(map(len, rows))
                lines = ["| " + " | ".join(row + [""] * (width - len(row))) + " |" for row in rows]
                lines.insert(1, "| " + " | ".join(["---"] * width) + " |")
                blocks.append("\n".join(lines))
    if not any(block.startswith("| ") for block in blocks):
        return ""
    text = "\n\n".join(blocks)
    return text if len(text) <= 150_000 else text[:150_000].rsplit("\n", 1)[0]

def archive_document_supplements(client, pmcid, attachments, question):
    """Read documents named by the same article version in its JATS supplements."""
    version = attachments.get("version", "")
    number = version.removeprefix(str(pmcid).upper() + ".")
    if version == number or not number.isascii() or not number.isdigit():
        return
    names = attachments.get("files") or []
    if any(name.lower().endswith((".xlsx", ".zip")) for name in names):
        return  # Keep the existing spreadsheet route first for mixed supplements.
    requested = set(re.findall(r"(?<![A-Z0-9])S[0-9]+[A-Z]?(?![A-Z0-9])", question.upper()))
    if requested:
        # The publisher's table number is unrelated to the archive filename.
        # Prefer explicit references before spending the existing file limit.
        named = set()
        for name, caption in (attachments.get("captions") or {}).items():
            label = re.match(r"(?:Supplementary\s+)?Table\s+(S[0-9]+[A-Z]?)\b"
                             r"|(S[0-9]+[A-Z]?)\s+Table\b", caption, re.I)
            if label and (label[1] or label[2]).upper() in requested:
                named.add(name)
        names = sorted(names, key=lambda name: name not in named)
    for name in names:
        if client.remaining <= 1:
            break
        suffix = PurePosixPath(name).suffix.lower()
        if suffix not in {".pdf", ".docx"} or PurePosixPath(name).name != name:
            continue
        url = f"{_BUCKET}/{quote(version, safe='')}/{quote(name, safe='')}"
        try:
            client.permit(engine="pubmed")
            limit = _MAX_OBJECT if suffix == ".docx" else 20_000_000
            raw = client.read_bytes(url, limit=limit, request_seconds=12, service="pubmed")
            if suffix == ".docx":
                with ZipFile(BytesIO(raw)) as package:
                    text = _word_tables(package)
            else:
                text = pdf_supplement_text(raw)
            if text:
                yield url, text
        except (OSError, ValueError, BadZipFile, KeyError, ET.ParseError):
            continue


def publisher_table_supplements(client, source):
    """Read article-bound spreadsheets and Word tables in the existing request budget."""
    from bs4 import BeautifulSoup
    from .pmc_identity import publisher_article_ids
    from .publisher_identity import publisher_url_pii, source_piis
    from .record_identity import bind_record_provenance, make_record_provenance
    from .source_identity import identity_fields, identity_provenance

    def word_document(url):
        def read_range(request):
            data = client.read_bytes(url, limit=_MAX_OBJECT, headers={
                "Range": request, "Accept-Encoding": "identity",
            })
            positions = getattr(client, "content_range", None)
            if positions is None:
                return 0, len(data), data
            match = re.fullmatch(r"bytes ([0-9]{1,15})-([0-9]{1,15})/([0-9]{1,15})", positions)
            if not match:
                raise ValueError("Invalid Word archive response range")
            start, end, total = map(int, match.groups())
            if end >= total or end - start + 1 != len(data):
                raise ValueError("Incomplete Word archive response range")
            return start, total, data

        start, total, tail = read_range("bytes=-65557")
        if start + len(tail) != total:
            raise ValueError("Word archive directory is incomplete")
        if 0 < start <= len(tail):
            offset, actual_total, prefix = read_range(f"bytes=0-{start - 1}")
            if offset != 0 or actual_total != total or len(prefix) != start:
                raise ValueError("Word archive range changed during read")
            start, tail = 0, prefix + tail
        if start == 0:
            with ZipFile(BytesIO(tail)) as package:
                return _word_tables(package)

        class PackageReader:
            """Expose bounded byte ranges to the standard ZIP reader."""

            def __init__(self):
                self.position = 0
                self.blocks = [(start, tail)]

            def tell(self):
                return self.position

            def seek(self, offset, whence=0):
                position = (0, self.position, total)[whence] + offset
                if position < 0:
                    raise OSError("Negative position in Word archive")
                self.position = position
                return position

            def seekable(self):
                return True

            def read(self, size=-1):
                first = self.position
                end = total if size < 0 else min(total, first + size)
                if end <= first:
                    return b""
                for offset, data in self.blocks:
                    if offset <= first and end <= offset + len(data):
                        self.position = end
                        return data[first - offset:end - offset]
                if end - first > _MAX_OBJECT:
                    raise ValueError("Word archive member exceeds read limit")
                stop = min(total, max(end, first + 32768))
                offset, actual_total, data = read_range(f"bytes={first}-{stop - 1}")
                if (actual_total != total or offset != first
                        or len(data) != stop - first):
                    raise ValueError("Word archive range changed during read")
                self.blocks.append((offset, data))
                self.position = end
                return data[:end - first]

        with ZipFile(PackageReader()) as package:
            return _word_tables(package)

    url = source.get("_body_url")
    known = identity_fields(source)
    doi = known.get("doi")
    if not doi or client.remaining < 1:
        return
    links = {}
    if url:
        if client.remaining < 2:
            return
        page = client.read(url)
        actual, _ = publisher_article_ids(page)
        if actual.get("doi") != known["doi"] or any(actual[k] != known[k] for k in known.keys() & actual.keys()):
            return
        article = BeautifulSoup(page, "html.parser").find("article")
        if article is None:
            return
        for section in article.find_all("section"):
            if section.find_parent("article") is not article:
                continue
            heading = section.find(["h2", "h3", "h4"])
            if not heading or heading.find_parent("section") is not section:
                continue
            if not heading.get_text(" ", strip=True).casefold().startswith(("supplementary", "supplemental", "supporting information")):
                continue
            for anchor in section.select("a[href]"):
                if anchor.find_parent("article") is not article or anchor.find_parent("section") is not section:
                    continue
                target = urljoin(client.final_url or url, anchor["href"])
                parsed = urlsplit(target)
                if parsed.scheme in {"https", "http"} and parsed.path.casefold().endswith((".xlsx", ".docx")):
                    links[target] = None
    else:
        proof = identity_provenance(source)
        if proof["status"] != "confirmed" or not doi.startswith("10.1016/"):
            return
        # The CDN locator must come from an article-bound index record. The
        # DOI registry need only identify the DOI for its own landing URL.
        identified = source_piis({}, proof)
        verified = source.get("_verify") or {}
        crossref = (verified.get("record_provenance") if verified.get("verified") is True else None)
        receipts = (source.get("record_provenance"), crossref)
        for receipt in receipts:
            if isinstance(receipt, dict) and receipt.get("provider") == "crossref":
                binding = bind_record_provenance({"title": source.get("title")}, {"doi": doi}, receipt)
                if binding["status"] == "conflict":
                    return
                if binding["status"] == "confirmed" and (pii := publisher_url_pii(receipt.get("primary_url"))):
                    identified.add(pii)
        indexed = make_record_provenance("pubmed", getattr(client, "pubmed_summary", None))
        if indexed and bind_record_provenance(source, known, indexed)["status"] == "confirmed":
            identified.update(source_piis({}, {"status": "confirmed", **indexed}))
        if len(identified) != 1 or not source_piis(source, proof) <= identified:
            return
        pii, = identified
        links[f"https://ars.els-cdn.com/content/image/1-s2.0-{pii}-mmc1.docx"] = None
    # Keep the existing workbook-first behavior when the article links both formats.
    for target in sorted(links, key=lambda link: not urlsplit(link).path.casefold().endswith(".xlsx")):
        if client.remaining <= 0:
            break
        try:
            if urlsplit(target).path.casefold().endswith(".docx"):
                text = word_document(target)
            else:
                text = _workbook_text(client.read_bytes(target, limit=_MAX_OBJECT))
            if text:
                yield target, text
        except (OSError, ValueError, BadZipFile, KeyError, RuntimeError, ET.ParseError):
            continue
