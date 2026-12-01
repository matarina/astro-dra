"""Read a public DOI landing page with the operator's local Chromium."""
import os
import re
import time
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit

from bs4 import BeautifulSoup


_BACKMATTER_HEADINGS = {
    "data availability", "data availability statement", "supporting information",
    "supplementary information", "references", "citing literature",
    "acknowledgments", "acknowledgements", "author contributions",
}
_BODY_HEADING = re.compile(
    r"^(?:[\d.]+\s+)?(?:introduction|background|methods|materials and methods|"
    r"results|discussion|conclusions?)\b", re.I
)
_CHINESE_BODY_HEADING = re.compile(
    r"^(?:\d+(?:\.\d+)*\s*)?(?:引言|材料与方法|数据采集与处理方法|"
    r"实验方法|研究方法|结果|数据描述|讨论|结论)"
)
SAGE_ACCESS_OPTIONS = 'article button[data-category="restricted-access"][data-action="get-access"]'


def publisher_backmatter_only(text):
    """Identify a publisher excerpt that starts and stays in the back matter."""
    if not isinstance(text, str):
        return False
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return (bool(lines) and lines[0].casefold().rstrip(":") in _BACKMATTER_HEADINGS
            and not any(_BODY_HEADING.fullmatch(line.rstrip(":")) for line in lines[1:]))


_HEADINGS = re.compile(r"^h[1-6]$")
_OMITTED_SECTION = re.compile(
    r"^(?:[\d.]+\s+)?(?:references|bibliography|literature cited|参考文献|abstract|摘要)[:：]?$", re.I
)


def _without_spacing(text):
    return "".join(char for char in text.casefold() if char.isalnum())


def public_article_body(page, abstract=""):
    """Extract rendered article prose and the tables and captions supplied alongside it."""
    from trafilatura import extract
    from trafilatura.settings import use_config

    soup = BeautifulSoup(page, "html.parser")
    if not abstract:
        meta = soup.select_one('meta[name="citation_abstract"][content], meta[name="dc.description" i][content]')
        abstract = meta["content"] if meta else ""
    for node in soup.select(
        'nav, header, footer, aside, script, style, [hidden], [aria-hidden="true"], '
        '.abstract, #abstract, .article-summary, [id^="abstract-" i], [id^="abssec" i], [class*="abstract" i], '
        '[itemprop="abstract"], [role="doc-abstract"], [role="doc-bibliography"], '
        '.references, #references, .ref-list, .article-refList'
    ):
        node.decompose()
    for heading in soup.find_all(_HEADINGS):
        if not heading.name or not _OMITTED_SECTION.fullmatch(heading.get_text(" ", strip=True)):
            continue
        level = int(heading.name[1])
        for sibling in list(heading.find_next_siblings()):
            next_heading = sibling if _HEADINGS.match(sibling.name) else sibling.find(_HEADINGS)
            if next_heading and int(next_heading.name[1]) <= level:
                break
            sibling.decompose()
        heading.decompose()

    # Some journals mark numbered section titles with a plain div. Make the
    # label visible to the extractor even when it drops a short heading.
    for title in soup.select('.sec > div:first-child'):
        if not title.find(True) and re.match(r'^\d+[.\d]*\s+\S', title.get_text(strip=True)):
            title.name = 'h3'
            title['data-section-title'] = ''

    # Keep tables and captions separately so their text cannot qualify an
    # abstract as article prose. Retain cell boundaries, including empty cells.
    additions = []
    for node in soup.select("figcaption, .figure-caption, .html-caption, table"):
        if not node.name:
            continue
        if node.name == "table":
            rows = []
            for row in node.select("tr"):
                if row.find_parent("table") is node:
                    cells = row.find_all(["th", "td"], recursive=False)
                    if cells:
                        rows.append(" | ".join(cell.get_text(" ", strip=True) for cell in cells))
            if len(rows) >= 2 and any(" | " in row for row in rows):
                caption = node.find("caption")
                additions.append("\n".join(([caption.get_text(" ", strip=True)] if caption else []) + rows))
        else:
            additions.append(node.get_text(" ", strip=True))
        node.decompose()

    registered = _without_spacing(abstract or "")
    witnesses = []
    unheaded_prose = []
    body_section = None
    for node in soup.find_all(["h1", "h2", "h3", "h4", "h5", "h6", "p", "div"]):
        if node.name == "div" and node.find(["p", "div", "section"]):
            continue
        line = node.get_text(" ", strip=True)
        if _HEADINGS.match(node.name):
            if _BODY_HEADING.match(line) or _CHINESE_BODY_HEADING.match(line):
                body_section = True
            elif line.casefold().rstrip(":") in _BACKMATTER_HEADINGS:
                body_section = False
            continue
        key = _without_spacing(line)
        if not key or key in registered:
            continue
        if node.name == "div" and len(key) >= 100 and not node.find(_HEADINGS):
            node.name = "p"
        if body_section is False:
            continue
        if body_section or node.find_parent(attrs={"itemprop": "articleBody"}):
            if not witnesses or key != witnesses[-1]:
                witnesses.append(key[:100])
        elif len(key) >= 160 and node.find_parent("article"):
            unheaded_prose.append(key[:100])
    if len(set(unheaded_prose)) >= 2:
        witnesses.extend(unheaded_prose)
    if not witnesses:
        return ""

    config = use_config()
    config.set("DEFAULT", "MIN_EXTRACTED_SIZE", "1")
    for title in soup.select("[data-section-title]"):
        title.name = "p"
    for emphasis in soup.select("strong, b"):
        emphasis.unwrap()
    html = str(soup) if soup.html else f"<html><body>{soup}</body></html>"
    text = extract(html, output_format="markdown", favor_recall=True,
                   include_tables=False, include_comments=False, config=config) or ""
    text = re.sub(r"^#{1,6}\s+", "", text, flags=re.M).strip()
    normalized = _without_spacing(text)
    if not any(key in normalized for key in witnesses) or publisher_backmatter_only(text):
        return ""
    return "\n\n".join([text, *dict.fromkeys(part for part in additions if part and part not in text)])


def public_page_kind(page):
    from .article_routes import page_kind
    from .pmc_identity import publisher_preview_text

    kind = page_kind(page)
    if kind != "html":
        return kind
    if publisher_preview_text(page) is not None:
        return "publisher_preview"
    soup = BeautifulSoup(page, "html.parser")
    if soup.select_one(".rendering_researchoutput_abstractportal") and not soup.select_one(".fulltext-view, [itemprop='articleBody']"):
        return "publisher_preview"
    for heading in soup.select("title, h1"):
        text = heading.get_text(" ", strip=True)
        if re.match(r"^(?:subscribe to access|purchase access)\b", text, re.I):
            return "paywall"
        if re.match(r"^(?:log in|login|sign in|authentication required|institutional access)\b", text, re.I):
            return "authentication_required"
        if re.match(r"^too many requests\b", text, re.I):
            return "rate_limited"
    return kind


def observed_access_barrier(page):
    """Identify an explicit verification or payment screen from the rendered page."""
    soup = BeautifulSoup(page, "html.parser")
    headings = " ".join(node.get_text(" ", strip=True) for node in soup.select("title, h1, h2"))
    if (soup.h1 and soup.h1.get_text(" ", strip=True).casefold() == "cookies must be enabled"
            and "reload this page to continue" in soup.get_text(" ", strip=True).casefold()):
        return "cookie_required"
    if (re.search(r"(?:security|human) verification|"
                  r"verif(?:y|ying) (?:that )?you are human|checking your browser",
                  headings, re.I)
            or soup.select_one('iframe[src*="challenges.cloudflare.com"], '
                               'form[action*="/cdn-cgi/challenge-platform/"]')
            or ("just a moment" in headings.casefold()
                and re.search(r"/cdn-cgi/challenge-platform/|_cf_chl_opt", page, re.I))):
        return "human_verification"
    if (re.search(r"subscribe to access|purchase access", headings, re.I)
            or soup.select_one('[data-test="institution-access-preview"]')):
        return "paywall"
    actions = {node.get_text(" ", strip=True).casefold() for node in soup.select("a, button")}
    if ({"add to cart", "log in for subscribers"} <= actions
            or {"buy", "individual subscribers sign in for access"} <= actions):
        return "paywall"
    if soup.select_one(f'{SAGE_ACCESS_OPTIONS}[aria-expanded="true"]'):
        for dialog in soup.select('[role="dialog"]:not([hidden]):not([aria-hidden="true"])'):
            options = dialog.get_text(' ', strip=True).casefold()
            if ('access options' in options and 'personal subscription' in options
                    and 'purchases' in options and 'institution' in options):
                return 'paywall'
    if soup.html and str(soup.html.get("lang", "")).casefold().startswith("zh"):
        visible_text = " ".join(soup.stripped_strings)
        if (re.search(r"需要\s*(?:JoVE\s*)?订阅才能(?:观看|查看)此内容", visible_text, re.I)
                and re.search(r"访问受限[。．.]\s*请登录或开始试用以查看此内容", visible_text)):
            return "paywall"
    for element in soup.select("main, article, [role=main]"):
        text = " ".join(element.stripped_strings)
        if re.search(r"preview of subscription content|"
                     r"(?:buy|purchase) (?:this )?(?:article|chapter)", text, re.I):
            return "paywall"
    return None


def click_enabled():
    from . import challenge_click

    return challenge_click.enabled() and challenge_click.available()


def budget(timeout):
    """Give the browser the configured dwell on top of its render ceiling."""
    if not click_enabled():
        return timeout
    try:
        dwell = int(os.environ.get("LDR_HEADED_CHALLENGE_DWELL", "45"))
    except ValueError:
        dwell = 45
    return timeout + max(0, dwell)


def _dwell(page, body_ready, deadline):
    """Keep the window up on a challenge page and try to get past it.

    A checkbox found by pixel match is clicked; the page is re-read either way,
    so a human who clicks it by hand is noticed just as well. Returns the page
    HTML once a body is ready, else None.
    """
    from . import challenge_click

    clickable = challenge_click.enabled() and challenge_click.available()
    grace = time.monotonic() + min(8.0, max(0.0, deadline - time.monotonic()))
    clicked = {}
    while time.monotonic() < deadline:
        html = page.content()
        if body_ready(html):
            return html
        if not clickable:
            page.wait_for_timeout(min(500, max(1, int((deadline - time.monotonic()) * 1000))))
            continue
        found = False
        try:
            target = challenge_click.find(os.getpid())
        except Exception:
            target = None
        if target is not None:
            found = True
            window_id, (x, y, width, height, _) = target
            spot = (window_id, round(x + width / 2), round(y + height / 2))
            if time.monotonic() - clicked.get(spot, 0) > 3:
                clicked[spot] = time.monotonic()
                try:
                    challenge_click.click(*spot)
                except Exception:
                    clicked.pop(spot, None)
                page.wait_for_timeout(1500)
                continue
        if not found and time.monotonic() > grace:
            return None
        page.wait_for_timeout(min(600, max(1, int((deadline - time.monotonic()) * 1000))))
    return None


def render_headed_article(url, executable, timeout, permit, body_ready):
    """Return HTML, final URL and status using the existing guarded request path."""
    from playwright.sync_api import Error, TimeoutError as BrowserTimeout, sync_playwright
    from local_deep_research.research_library.downloaders.playwright_html import (
        PlaywrightHTMLDownloader, _DISABLE_WEBRTC_JS,
    )
    deadline = time.monotonic() + timeout

    def remaining_ms():
        milliseconds = int((deadline - time.monotonic()) * 1000)
        if milliseconds <= 0:
            raise TimeoutError("Local Chromium retrieval budget exhausted")
        return milliseconds

    class Downloader(PlaywrightHTMLDownloader):
        def _redirect_target(self, current_url, response):
            target = super()._redirect_target(current_url, response)
            if target:
                permit(url=target)
                # A fulfilled Playwright redirect retains the initiating origin.
                if urlsplit(target).netloc != urlsplit(current_url).netloc or (
                    urlsplit(target).scheme != urlsplit(current_url).scheme
                ):
                    raise PermissionError("Browser redirect changed origin")
            return target

        def _apply_hop_cookie_header(self, request, options, cookie_header_override):
            super()._apply_hop_cookie_header(request, options, cookie_header_override)
            options["timeout"] = remaining_ms()

    class TrackedRoute:
        def __init__(self, route):
            self.route = route

        def __getattr__(self, name):
            return getattr(self.route, name)

        def fulfill(self, *, response):
            nonlocal final_url
            if self.request.is_navigation_request():
                try:
                    frame = self.request.frame
                except Error:
                    frame = None  # Initial requests for new frames may precede the frame.
                if frame == page.main_frame:
                    final_url = response.url
            self.route.fulfill(response=response)

    downloader = Downloader(timeout=timeout, wait_until="domcontentloaded")
    final_url = url

    def guarded_route(route):
        try:
            if urlsplit(route.request.url).scheme in {"http", "https"}:
                permit(url=route.request.url)
            downloader._playwright_route_guard(TrackedRoute(route))
        except (PermissionError, TimeoutError):
            route.abort("blockedbyclient")

    profile_root = Path.home() / "snap/chromium/common"
    try:
        permit(url=url)
        if not downloader._robots_allows(url):
            return "", url, "robots_denied"
        profile_root.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(prefix="dra-article-", dir=profile_root) as profile:
            with sync_playwright() as playwright:
                context = playwright.chromium.launch_persistent_context(
                    profile, executable_path=executable, headless=False, chromium_sandbox=os.environ.get("LDR_HEADED_CHROMIUM_SANDBOX", "1") != "0",
                    timeout=remaining_ms(), service_workers="block", accept_downloads=False,
                )
                try:
                    page = context.pages[0] if context.pages else context.new_page()
                    context.route("**/*", guarded_route)
                    context.route_web_socket("**/*", downloader._playwright_ws_guard)
                    context.add_init_script(_DISABLE_WEBRTC_JS)
                    response = page.goto(url, wait_until="domcontentloaded", timeout=remaining_ms())
                    if response and response.status >= 400 and response.status != 403:
                        return "", final_url, f"http_{response.status}"
                    observed = "render_timeout"
                    while time.monotonic() < deadline:
                        try:
                            html = page.content()
                        except Error as exc:
                            # A normal redirect can replace the document while
                            # Playwright is serializing it.
                            if "page is navigating and changing the content" not in str(exc).lower():
                                raise
                            remaining = int((deadline - time.monotonic()) * 1000)
                            if remaining <= 0:
                                break
                            page.wait_for_timeout(min(150, remaining))
                            continue
                        kind = public_page_kind(html)
                        if kind in {"paywall", "authentication_required", "rate_limited", "publisher_preview"}:
                            return html if kind == "publisher_preview" else "", final_url, kind
                        if kind == "access_challenge":
                            observed = "access_challenge"
                            # Keep the window up and click the checkbox when the
                            # patch matches; a challenge that clears on its own is
                            # noticed by the same poll (_dwell returns on body).
                            if solved := _dwell(page, body_ready, deadline):
                                return solved, final_url, "html"
                        if kind == "html" and body_ready(html):
                            visible_html = page.evaluate("""() => {
                                const clone = document.documentElement.cloneNode(true);
                                const original = document.body.querySelectorAll("*");
                                const copies = clone.querySelector("body").querySelectorAll("*");
                                for (let i = 0; i < original.length; i++) {
                                    const style = getComputedStyle(original[i]);
                                    if (style.display === "none" || style.visibility === "hidden" ||
                                        style.visibility === "collapse" || style.contentVisibility === "hidden") {
                                        copies[i].remove();
                                    }
                                }
                                return clone.outerHTML;
                            }""")
                            if body_ready(visible_html):
                                return visible_html, final_url, kind
                        remaining = int((deadline - time.monotonic()) * 1000)
                        if remaining <= 0:
                            break
                        page.wait_for_timeout(min(150, remaining))
                    if observed == "render_timeout" and response and response.status == 403:
                        observed = "http_403"
                    return "", final_url, observed
                finally:
                    context.close()
    except BrowserTimeout as exc:
        raise TimeoutError("Local Chromium timed out") from exc
    finally:
        downloader.close()
