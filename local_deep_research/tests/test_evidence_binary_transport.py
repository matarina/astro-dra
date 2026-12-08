from types import SimpleNamespace
import pytest
from research_verify.evidence_fetch import EvidenceFetcher


def test_binary_document_preserved_and_text_wrapper_keeps_previous_decode():
    raw=b'%PDF-1.7\n\xff\x00\x80';closed=[]
    def get(*a,**kw):return SimpleNamespace(raise_for_status=lambda:None,iter_content=lambda size:[raw[:4],raw[4:]],close=lambda:closed.append(True))
    fetch=EvidenceFetcher(get=get,requests=2)
    assert fetch.read_bytes('https://example.org/paper.pdf')==raw
    assert fetch.read('https://example.org/text')==raw.decode('utf-8',errors='replace')
    assert fetch.remaining==0 and len(closed)==2


def test_binary_path_retains_response_bound_and_closes_on_failure():
    closed=[]
    response=SimpleNamespace(raise_for_status=lambda:None,iter_content=lambda size:[b'12345'],close=lambda:closed.append(True))
    fetch=EvidenceFetcher(get=lambda *a,**kw:response,requests=1)
    with pytest.raises(TimeoutError):fetch.read_bytes('https://example.org/paper.pdf',limit=4)
    assert closed==[True]and fetch.remaining==0


def test_identity_response_above_declared_size_budget_is_closed_without_reading():
    closed = []

    def iter_content(size):
        pytest.fail("Declared oversized attachment must not be read")

    response = SimpleNamespace(headers={"Content-Length": "20"}, raise_for_status=lambda: None,
                               iter_content=iter_content, close=lambda: closed.append(True))
    fetch = EvidenceFetcher(get=lambda *args, **kwargs: response)
    with pytest.raises(TimeoutError, match="exceeds retrieval budget"):
        fetch.read_bytes("https://example.org/attachment.pdf", limit=4)
    assert closed == [True]


def test_encoded_content_length_does_not_replace_the_streaming_size_check():
    response = SimpleNamespace(headers={"Content-Length": "20", "Content-Encoding": "gzip"},
                               raise_for_status=lambda: None, iter_content=lambda size: [b"data"], close=lambda: None)
    fetch = EvidenceFetcher(get=lambda *args, **kwargs: response)
    assert fetch.read_bytes("https://example.org/attachment.txt", limit=4) == b"data"


def test_open_locations_resolves_legacy_handle_links_over_https(monkeypatch):
    import json
    from research_verify.article_routes import open_locations

    doi = "10.1000/field"
    record = {"doi": "https://doi.org/" + doi, "locations": [
        {"is_oa": True, "version": "publishedVersion",
         "landing_page_url": "http://hdl.handle.net/20.1000/field"},
        {"is_oa": True, "version": "acceptedVersion",
         "pdf_url": "https://repository.example.org/accepted.pdf"},
        {"is_oa": False, "version": "publishedVersion",
         "landing_page_url": "http://hdl.handle.net/20.1000/closed"},
        {"is_oa": True, "version": "publishedVersion",
         "landing_page_url": "http://hdl.handle.net.example.org/20.1000/field"},
        {"is_oa": True, "version": "publishedVersion",
         "landing_page_url": "http://repository.example.org/items/field"},
    ]}
    monkeypatch.delenv("UNPAYWALL_EMAIL", raising=False)
    client = SimpleNamespace(read=lambda *args, **kwargs: json.dumps(record))

    assert list(open_locations(client, doi)) == [
        ("https://hdl.handle.net/20.1000/field", "publishedVersion", False),
        ("https://repository.example.org/accepted.pdf", "acceptedVersion", True),
    ]


@pytest.mark.parametrize("scheme", ["https", "http"])
def test_known_doi_keeps_room_for_the_repository_and_its_pdf(monkeypatch, scheme):
    import json
    from research_verify import article_routes

    doi = "10.1000/field"
    title = "Ground temperature observations"
    doi_url = f"https://doi.org/{doi}"
    location = "https://repository.example.org/items/field"
    pdf = "https://repository.example.org/bitstreams/field/download"
    declared_pdf = pdf.replace("https", scheme, 1)
    sources = {
        "elink.fcgi": {"linksets": []},
        "esummary.fcgi": {"result": {"401": {"uid": "401", "title": title, "articleids": []}}},
        "https://www.ebi.ac.uk": {"resultList": {"result": []}},
        "https://api.openalex.org": {"doi": doi_url, "locations": [
            {"landing_page_url": url, "version": "publishedVersion", "is_oa": True}
            for url in (doi_url, location)
        ]},
        location: (f'<meta name="generator" content="DSpace 7.6">'
                   f'<meta name="citation_doi" content="{doi}">'
                   f'<meta name="citation_title" content="{title}">'
                   f'<meta name="citation_pdf_url" content="{declared_pdf}">'),
        pdf: "%PDF-1.7",
    }
    requested = []

    def get(url, **kwargs):
        requested.append(url)
        value = next((body for key, body in sources.items() if key in url), "")
        data = json.dumps(value) if isinstance(value, dict) else value
        return SimpleNamespace(status_code=200, url=url, raise_for_status=lambda: None,
                               iter_content=lambda size: [data.encode()], close=lambda: None)

    def pdf_body(data, *, first_page_matches):
        assert data.startswith(b"%PDF")
        assert first_page_matches(f"{title}\n{doi_url}")
        return "The original results."

    monkeypatch.delenv("UNPAYWALL_EMAIL", raising=False)
    monkeypatch.setattr(article_routes, "pdf_body", pdf_body)
    client = EvidenceFetcher(get=get, requests=5, allow_browser=False)
    result = client.source_article({"doi": doi, "title": title, "pmid": "401"})
    assert result["body"] == "The original results."
    assert len(requested) == 5
    assert requested[-2:] == [location, pdf]


@pytest.mark.parametrize("destination", ["bib23", "bib24", None])
def test_pdf_keeps_linked_reference_digits_separate(destination):
    from io import BytesIO
    from pypdf import PdfWriter
    from pypdf.generic import ArrayObject, DecodedStreamObject, DictionaryObject, NameObject
    from pypdf.generic import RectangleObject, TextStringObject
    from research_verify.article_routes import pdf_body

    writer = PdfWriter()
    page = writer.add_blank_page(width=300, height=300)
    font = DictionaryObject({
        NameObject("/Type"): NameObject("/Font"),
        NameObject("/Subtype"): NameObject("/Type1"),
        NameObject("/BaseFont"): NameObject("/Helvetica"),
    })
    page[NameObject("/Resources")] = DictionaryObject({
        NameObject("/Font"): DictionaryObject({NameObject("/F1"): font}),
    })
    stream = DecodedStreamObject()
    stream.set_data(b"BT /F1 12 Tf 10 25 Td (Sensor23 at site12.) Tj ET")
    page[NameObject("/Contents")] = writer._add_object(stream)
    if destination is not None:
        entry = DictionaryObject({
            NameObject("/Type"): NameObject("/Annot"),
            NameObject("/Subtype"): NameObject("/Link"),
            NameObject("/Rect"): RectangleObject([48, 23, 62, 38]),
            NameObject("/Dest"): TextStringObject(destination),
        })
        page[NameObject("/Annots")] = ArrayObject([writer._add_object(entry)])
        writer.add_named_destination(destination, page_number=0)
    raw = BytesIO()
    writer.write(raw)

    original = "Sensor23 at site12."
    expected = "Sensor [article-ref:23] at site12." if destination == "bib23" else original
    assert pdf_body(raw.getvalue(), first_page_matches=lambda text: text.strip() == original) == expected


@pytest.mark.parametrize("case", ["matching_file", "wrong_paper", "different_origin"])
def test_dspace_catalogue_follows_its_declared_pdf_with_article_identity(monkeypatch, case):
    from research_verify import article_routes

    doi = "10.1000/field"
    title = "Ground temperature observations"
    url = "https://repository.example.org/items/field"
    file = "https://repository.example.org/bitstreams/sample/download"
    href = "https://unrelated.example.org/report.pdf" if case == "different_origin" else file
    page = (f'<meta name="Generator" content="DSpace 7.6">'
            f'<meta name="citation_doi" content="{doi}">'
            f'<meta name="citation_title" content="{title}">'
            f'<meta name="citation_pdf_url" content="{href}">'
            '<main><p>Catalogue item. Download the full article.</p></main>')
    monkeypatch.setattr(article_routes, "open_locations", lambda *_: [(url, "publishedVersion", False)])
    client = EvidenceFetcher(allow_browser=False, browser_interactions=False)

    def read(url_to_read, **kwargs):
        if url_to_read != url:
            raise TimeoutError("No publisher response")
        client.final_url = url
        return page

    file_requests = []

    def read_bytes(file_to_read, **kwargs):
        file_requests.append(file_to_read)
        client.final_url = file_to_read
        return b"%PDF-1.7"

    def pdf_body(raw, *, first_page_matches=None):
        assert first_page_matches is not None
        line = f"{title}\nhttps://doi.org/{doi if case == 'matching_file' else '10.1000/other'}"
        return "The original results." if first_page_matches(line) else None

    monkeypatch.setattr(client, "read", read)
    monkeypatch.setattr(client, "read_bytes", read_bytes)
    monkeypatch.setattr(article_routes, "pdf_body", pdf_body)
    result = client.source_article({"doi": doi, "title": title})

    assert file_requests == ([] if case == "different_origin" else [file])
    if case == "matching_file":
        assert result["body"] == "The original results."
        assert result["url"] == file
    else:
        assert result is None
