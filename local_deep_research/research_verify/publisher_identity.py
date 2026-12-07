"""Article locators in publisher URLs and bibliographic records."""
import re
from urllib.parse import parse_qs, unquote, urlsplit


def nature_article_slug(url):
    """Read the article path component from a Nature HTML or PDF locator."""
    try:
        parsed = urlsplit(str(url or ""))
        host = (parsed.hostname or "").lower().rstrip(".")
    except ValueError:
        return None
    if (parsed.scheme not in {"http", "https"} or parsed.username or parsed.password
            or host not in {"nature.com", "www.nature.com"}):
        return None
    match = re.fullmatch(r"/articles/([a-z0-9][a-z0-9._-]*)/?", unquote(parsed.path), re.I)
    return match[1].removesuffix(".pdf") if match else None


def normalized_pii(value):
    """Return a packed serial PII from either publisher representation."""
    if not isinstance(value, str):
        return None
    value = value.strip().upper()
    if re.fullmatch(r"S[0-9]{4}-[0-9]{3}[0-9X]\([0-9]{2}\)[0-9]{5}-[0-9X]", value):
        value = re.sub(r"[-()]", "", value)
    return value if re.fullmatch(r"S[0-9]{7}[0-9X][0-9]{7}[0-9X]", value) else None


def publisher_url_pii(url):
    try:
        parsed = urlsplit(str(url or ""))
        host = (parsed.hostname or "").lower()
    except ValueError:
        return None
    if parsed.scheme not in {"http", "https"} or parsed.username or parsed.password:
        return None
    path = unquote(parsed.path)
    if host in {"sciencedirect.com", "www.sciencedirect.com"}:
        match = re.fullmatch(r"/science/article/(?:abs/)?pii/([^/]+)/?", path)
    elif host == "linkinghub.elsevier.com":
        match = re.fullmatch(r"/retrieve/pii/([^/]+)/?", path)
    elif host in {"cell.com", "www.cell.com"}:
        query_ids = parse_qs(parsed.query, keep_blank_values=True).get("pii", [])
        if path == "/action/showFullText":
            return normalized_pii(query_ids[0]) if len(query_ids) == 1 else None
        match = re.fullmatch(r"/(?:[a-zA-Z0-9_-]+/)+(?:fulltext|abstract)/([^/]+)/?", path)
        if not match:
            match = re.fullmatch(r"/(?:[a-zA-Z0-9_-]+/)+pdf/([^/]+?)(?:\.pdf)?/?", path)
        if query_ids and (not match or len(query_ids) != 1
                          or normalized_pii(query_ids[0]) != normalized_pii(match[1])):
            return None
    else:
        return None
    return normalized_pii(match[1]) if match else None

def source_piis(source, proof):
    """Return the article locators asserted by the URL and by bound metadata."""
    linked = publisher_url_pii(source.get("link") or source.get("url"))
    indexed = None
    if proof.get("status") == "confirmed":
        indexed = normalized_pii((proof.get("identifiers") or {}).get("serial_pii"))
    return {value for value in (linked, indexed) if value}
