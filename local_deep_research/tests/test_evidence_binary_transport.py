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
