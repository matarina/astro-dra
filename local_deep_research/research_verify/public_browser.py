"""Bounded native navigation in the separate public-network browser worker."""

import json
import os
import random
import re
import traceback
import socket
import subprocess
from socketserver import StreamRequestHandler, ThreadingUnixStreamServer
from threading import Lock
import time
from urllib.parse import urlsplit

try:  # The app container only speaks the socket and carries no driver.
    # Patchright drives the same Chromium but patches the runtime leaks that
    # make a Playwright session visible to Cloudflare; plain Playwright never
    # clears the publisher challenge from this worker's egress.
    from patchright.sync_api import Error as BrowserError, sync_playwright
except ImportError:  # pragma: no cover - exercised by the worker only
    BrowserError = Exception
    sync_playwright = None

SOCKET_PATH = "/run/dra-browser/browser.sock"
HTML_LIMIT = 2_000_000
RESPONSE_LIMIT = 13_000_000
MAX_WAIT = 16.0
# A click attempt buys extra dwell so the widget can react before the caller
# gives up on the page.
MAX_WAIT_CLICKED = 240.0
CLICK_SPACING = 3.0
# A cleared page whose body never materializes is still worth returning, but
# only once it has stopped growing.
SETTLED_DWELL = 20.0
# A document cut before its <body> will not grow one, so it is reloaded sooner.
BODYLESS_DWELL = 8.0
VERIFICATION_DWELL = 8.0
CLICK_SELECTORS = ("input[type=checkbox]", ".cb-lb", "label", ".cb-c")
# Cookie banners are ordinary page content, so their own buttons are reachable
# through the protocol even though the widget is not. A banner left up can
# cover the widget and the article, so it is dismissed before either is used.
CONSENT_SELECTORS = (
    "#onetrust-accept-btn-handler",
    "#truste-consent-button",
    "#didomi-notice-agree-button",
    '[data-test="accept-all"]',
    ".cc-btn.cc-allow",
    'button[aria-label*="accept all" i]',
)
CONSENT_LABELS = re.compile(
    r"^(?:accept all(?: cookies)?|allow all(?: cookies)?|i agree|agree|got it|ok,? got it)$",
    re.IGNORECASE,
)
# Cloudflare's per-session throttle page reloads itself after about 30 s.
THROTTLE_MARK = "high number of requests"
# The widget renders in a closed shadow root, so its checkbox is not reachable
# from script. At the context's 1280x720 viewport the box is fixed by the
# challenge stylesheet and the checkbox sits at its left edge.
WIDGET_VIEWPORT = (1280, 720)
WIDGET_POINT = (210, 340)
PROFILE_DIR = "/data/chromium-profile"
PROXY_SERVER = os.environ.get("DRA_PUBLIC_BROWSER_PROXY")
# Cloudflare leaves its challenge script in the document after the challenge
# clears, so the page title is what tells a settled article apart from the
# interstitial.
CHALLENGE_TITLES = (
    "just a moment",
    "performing security verification",
    "checking your browser",
    "verifying you are human",
    "attention required",
)
VISIBLE_JS = r"""(includeTables) => {
  const copy = document.documentElement.cloneNode(true);
  if (!document.body) return copy.outerHTML;
  const originals = document.body.querySelectorAll('*');
  const clones = copy.querySelectorAll('body *');
  originals.forEach((node, index) => {
    const style = getComputedStyle(node);
    if (style.display === 'none' || style.visibility === 'hidden' ||
        style.visibility === 'collapse' || style.contentVisibility === 'hidden') {
      clones[index].remove();
    }
  });
  if (includeTables) {
    // Some publishers place the table in a separate panel addressed by a
    // visible "View table" control. Copy only its table, at the control.
    const added = new Set();
    for (const control of copy.querySelectorAll('button, a[aria-controls], a[href^="#"]')) {
      const label = (control.getAttribute('aria-label') || control.textContent).trim();
      if (!/^(?:view|show|open) table(?:\s+\d+)?$/i.test(label)) continue;
      const link = control.closest('[aria-controls], [href^="#"]');
      const id = link?.getAttribute('aria-controls') || link?.getAttribute('href')?.slice(1);
      if (!id || added.has(id) || copy.querySelector('#' + CSS.escape(id) + ' table')) continue;
      const panel = document.getElementById(id);
      const table = panel?.matches('table') ? panel : panel?.querySelector('table');
      if (!table || !table.rows.length) continue;
      const result = table.cloneNode(true);
      result.removeAttribute('id');
      if (!result.caption) result.createCaption().textContent = label.replace(/^\S+\s+/, '');
      link.after(result);
      added.add(id);
    }
  }
  return copy.outerHTML;
}"""


def fetch_page(path, url, timeout, click=False):
    timeout = min(MAX_WAIT_CLICKED if click else MAX_WAIT, timeout)
    with socket.socket(socket.AF_UNIX) as connection:
        connection.settimeout(timeout + 2)
        connection.connect(path)
        request = json.dumps({"url": url, "timeout": timeout, "click": click})
        connection.sendall(request.encode() + b"\n")
        with connection.makefile("rb") as response:
            result = json.loads(response.readline(RESPONSE_LIMIT))
    return result.get("html", ""), result["url"], result["status"]


def challenge_title(page):
    """True while the document still presents the interstitial's title."""
    try:
        title = (page.title() or "").lower()
    except Exception:  # navigating, or a detached page
        return True
    return title.startswith("loading http") or any(mark in title for mark in CHALLENGE_TITLES)


def challenge_frames(page):
    """Frames that can hold the verification widget (cross-origin, no JS access)."""
    for frame in page.frames:
        url = frame.url or ""
        if "challenges.cloudflare.com" in url or "/cdn-cgi/challenge-platform/" in url:
            yield frame


def accept_consent(page):
    """Press a cookie banner's accept button once; return its label or "".

    Only buttons inside the viewport are pressed so a footer link that carries
    the same text is not followed somewhere else.
    """
    def usable(element):
        try:
            if not element.is_visible():
                return False
            box = element.bounding_box()
        except BrowserError:
            return False
        return bool(box and box["width"] >= 8 and box["height"] >= 8
                    and box["y"] + box["height"] / 2 <= WIDGET_VIEWPORT[1])

    def press(element, label):
        try:
            element.click(timeout=1_500)
        except BrowserError:
            return ""
        return label

    for selector in CONSENT_SELECTORS:
        try:
            element = page.query_selector(selector)
        except BrowserError:
            continue
        if element is not None and usable(element):
            if label := press(element, selector):
                return label
    try:
        candidates = page.query_selector_all("button, a[role=button]")
    except BrowserError:
        return ""
    for element in candidates[:40]:
        try:
            text = (element.inner_text() or "").strip()
        except BrowserError:
            continue
        if text and CONSENT_LABELS.match(text) and usable(element):
            if label := press(element, text):
                return label
    return ""


def click_challenge(page):
    """Press the human-verification control once; return how it was reached.

    A real X pointer press is what the widget reacts to, so the pointer is
    aimed at the widget's position first. Elements are used through the
    browser protocol only when X input is unavailable: protocol clicks alone
    leave the widget spinning.
    """
    try:
        label = accept_consent(page)
    except BrowserError:
        label = ""
    if label:
        print(f"[consent] accepted {label}", flush=True)
    try:
        widget = page.query_selector("#challenge-stage")
        if widget is None:
            widget = next(
                (
                    element
                    for element in page.query_selector_all("iframe")
                    if "challenge" in (element.get_attribute("src") or "")
                ),
                None,
            )
        box = widget.bounding_box() if widget is not None else None
    except BrowserError:
        box = None
    # A persistent context may report no viewport at all; the widget keeps the
    # fixed position the stylesheet gives it for this window size, so the
    # measured point is used whenever the box has gone missing mid-challenge.
    viewport = getattr(page, "viewport_size", None) or {}
    if box:
        point = (box["x"] + 18, box["y"] + box["height"] / 2)
    elif (viewport.get("width"), viewport.get("height")) in (WIDGET_VIEWPORT, (None, None)):
        point = WIDGET_POINT
    else:
        point = None
    if point is not None and press_at(page, point, measured=bool(box)):
        return "position" if box else "point"
    for frame in challenge_frames(page):
        for selector in CLICK_SELECTORS:
            try:
                element = frame.query_selector(selector)
            except BrowserError:
                element = None
            if element is None:
                continue
            try:
                element.click(timeout=2_000)
                return "widget"
            except BrowserError:
                continue
    if point is None:
        return ""
    page.mouse.move(point[0] - 6, point[1] - 4)
    page.mouse.click(point[0], point[1], delay=60)
    return "position" if box else "point"


def pointer():
    """Current pointer position, or None when X cannot be asked."""
    try:
        out = subprocess.run(
            ["xdotool", "getmouselocation", "--shell"],
            capture_output=True, text=True, timeout=5, check=False,
        ).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    values = dict(
        line.split("=", 1) for line in out.splitlines() if "=" in line
    )
    try:
        return int(values["X"]), int(values["Y"])
    except (KeyError, ValueError):
        return None


def walk(start, end):
    """Move the pointer along a human-ish curve and settle on `end`.

    A straight jump reads as synthetic, so the path bends off the direct line,
    starts briskly, slows into the target and wobbles by a pixel or two.
    """
    (x0, y0), (x1, y1) = start, end
    dx, dy = x1 - x0, y1 - y0
    distance = max(1.0, (dx * dx + dy * dy) ** 0.5)
    spread = random.uniform(0.08, 0.18) * distance
    bend = 1 if random.random() < 0.5 else -1
    cx1, cy1 = x0 + dx * 0.3 - dy / distance * spread * bend, y0 + dy * 0.3 + dx / distance * spread * bend
    cx2, cy2 = x0 + dx * 0.72 + dy / distance * spread * 0.4 * bend, y0 + dy * 0.72 - dx / distance * spread * 0.4 * bend
    steps = random.randint(14, 22)
    for step in range(1, steps + 1):
        t = step / steps
        ease = t * t * (3 - 2 * t)
        sx = (1 - ease) ** 3 * x0 + 3 * (1 - ease) ** 2 * ease * cx1 + 3 * (1 - ease) * ease * ease * cx2 + ease ** 3 * x1
        sy = (1 - ease) ** 3 * y0 + 3 * (1 - ease) ** 2 * ease * cy1 + 3 * (1 - ease) * ease * ease * cy2 + ease ** 3 * y1
        wobble = (1 - ease) * random.uniform(-1.5, 1.5)
        subprocess.run(
            ["xdotool", "mousemove", str(int(sx + wobble)), str(int(sy - wobble))],
            check=False, timeout=5,
        )
        time.sleep(random.uniform(0.012, 0.02))
    subprocess.run(["xdotool", "mousemove", str(int(x1)), str(int(y1))], check=False, timeout=5)


# Where the last confident match saw the widget, and when. While the pointer
# rests on the widget and while the widget is checked or spinning its pixels
# drift from the idle templates (scores fall to about 0.45), so the widget can
# stop matching even though it has not moved. The remembered point outranks the
# fixed fallback but not a live widget box, and it expires with the challenge.
LAST_AIM = [(), 0.0]
AIM_MEMORY = 120.0
AIM_NEAR = 0.35
AIM_RADIUS = 160


def press_at(page, point, measured=False):
    """Press the widget with real X input at the point the pixels show.

    Protocol-injected Playwright clicks leave the Cloudflare widget spinning;
    ordinary XTEST events (as a user's mouse would produce) move it on. The
    widget is located by template match so a moved or resized box is still hit,
    and the pointer travels there instead of jumping.
    """
    try:
        geometry = page.evaluate(
            "() => ({sx: window.screenX, sy: window.screenY, ow: window.outerWidth,"
            " iw: window.innerWidth, oh: window.outerHeight, ih: window.innerHeight})"
        )
    except (BrowserError, AttributeError, KeyError, TypeError):
        return False
    remembered = LAST_AIM[0] if time.monotonic() - LAST_AIM[1] < AIM_MEMORY else ()
    found, score, note = (), 0.0, "unusable"
    try:  # The matcher needs the imaging stack; the geometry point still works without it.
        from .widget_match import locate

        # A page still loading fonts can hold a screenshot for its full default
        # timeout; the click is worth more than a perfectly settled frame.
        found, score = locate(
            page.screenshot(timeout=5_000), threshold=AIM_NEAR if remembered else None
        )
        note = f"template {found} score {score:.2f}" if found else f"no match {score:.2f}"
    except (BrowserError, ImportError, AttributeError, TypeError, OSError, ValueError) as exc:
        note = f"unmatched {type(exc).__name__}"
    if found and remembered and sum(
        abs(a - b) for a, b in zip(found, remembered)
    ) > AIM_RADIUS:
        # A weak match somewhere else is more likely other page furniture than
        # the widget; the widget only ever moves a few pixels mid-challenge.
        found, note = (), f"{note} off-memory"
    if found:
        LAST_AIM[:] = [found, time.monotonic()]
    print(f"[aim] {note}", flush=True)
    # A live widget box is this page's truth; the memory only stands in when
    # the box is gone and the pixels no longer match.
    target = found or (remembered if not measured else ()) or point
    x = geometry["sx"] + (geometry["ow"] - geometry["iw"]) // 2 + target[0]
    y = geometry["sy"] + geometry["oh"] - geometry["ih"] + target[1]
    try:
        origin = pointer()
        if origin is not None:
            walk(origin, (x, y))
        else:
            subprocess.run(["xdotool", "mousemove", str(int(x)), str(int(y))], check=False, timeout=5)
        time.sleep(random.uniform(0.09, 0.16))
        subprocess.run(["xdotool", "mousedown", "1"], check=False, timeout=5)
        time.sleep(random.uniform(0.06, 0.09))
        subprocess.run(["xdotool", "mouseup", "1"], check=False, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return False
    return True


def render(url, timeout, click=False):
    from patchright.sync_api import Error

    from .headed_article import (
        SAGE_ACCESS_OPTIONS, observed_access_barrier, public_article_body, public_page_kind,
    )

    def bodyless(html):
        return BODYLESS_DWELL if "<body" not in html.lower() else SETTLED_DWELL

    def refetch(html, current):
        """Reread the page from inside the document: (url, text) or ("", "").

        The renderer truncates this publisher's response right after </head>
        and never streams the body, while a same-origin fetch of the same URL
        carries the clearance cookie and returns the whole article.
        """
        for target in dict.fromkeys((full_text_target(html, current), current)):
            try:
                text = page.evaluate(
                    "async (u) => { const r = await fetch(u, {credentials: 'include'});"
                    " return r.ok ? await r.text() : ''; }",
                    target,
                )
            except Error:
                text = ""
            if text and "<body" in text.lower() and public_article_body(text):
                return target, text
        return "", ""

    def full_text_target(html, current):
        """The page the cut stream named as its own full-text view."""
        match = re.search(r'name="citation_full_html_url"[^>]*content="([^"]+)"', html)
        if match is None:
            match = re.search(r'content="([^"]+)"[^>]*name="citation_full_html_url"', html)
        return match.group(1).replace("&amp;", "&") if match else current

    start = time.monotonic()
    deadline = start + timeout
    final_url, observed = url, "render_timeout"

    def remaining():
        return max(1, int(1000 * (deadline - time.monotonic())))

    with sync_playwright() as playwright:
        try:
            os.makedirs(PROFILE_DIR, exist_ok=True)
        except OSError:
            pass
        # A persistent profile keeps the clearance cookie across calls, so a
        # second paper in the same run does not repeat the challenge.
        context = playwright.chromium.launch_persistent_context(
            PROFILE_DIR, executable_path="/usr/bin/chromium", headless=False,
            chromium_sandbox=False, timeout=remaining(),
            viewport={"width": WIDGET_VIEWPORT[0], "height": WIDGET_VIEWPORT[1]},
            args=["--disable-blink-features=AutomationControlled"],
            service_workers="block", accept_downloads=False,
            **({"proxy": {"server": PROXY_SERVER}} if PROXY_SERVER else {}),
        )
        try:
            page = context.pages[0] if context.pages else context.new_page()
            main_status = {}

            def on_response(response):
                request = response.request
                if request.is_navigation_request() and request.frame == page.main_frame:
                    main_status[response.url] = response.status

            page.on("response", on_response)
            try:
                page.goto(url, wait_until="commit", timeout=remaining())
            except Error as exc:
                print(f"[trace 0.0 goto {type(exc).__name__}: {exc}", flush=True)
                return "", page.url if page.url != "about:blank" else url, "render_timeout"
            previous = None
            last_progress = time.monotonic()
            clicked_at, clicked, clicks = 0.0, "", 0
            settled_at, settled_len, last_len, reloads = None, None, 0, 0

            def stable(html, dwell=SETTLED_DWELL):
                """True once the document has stopped growing for the dwell."""
                nonlocal settled_at, settled_len
                if len(html) != settled_len:
                    settled_at, settled_len = time.monotonic(), len(html)
                    return False
                return time.monotonic() - settled_at >= dwell

            def visible_or(fallback):
                """Visible rendering of the document, raw when it has no body."""
                try:
                    return page.evaluate(VISIBLE_JS)
                except Error:
                    return fallback

            challenge_at = blank_at = content_at = None
            verification_seen = None
            reopens = restarts = 0
            consent_at = 0.0
            access_options_at = None
            fallback, html, html_url, kind = "", "", "", None
            throttle_waits = 0
            traced_at = 0.0
            while time.monotonic() < deadline:
                final_url = page.url
                if urlsplit(final_url).scheme not in {"http", "https"}:
                    # A reload briefly parks the tab on about:blank; a throttled
                    # publisher can leave it there, so the navigation is
                    # restarted rather than given up on.
                    if blank_at is None:
                        blank_at = time.monotonic()
                    if time.monotonic() - blank_at < 10:
                        page.wait_for_timeout(200)
                        continue
                    blank_at = None
                    if reopens < 2:
                        reopens += 1
                        try:
                            page.goto(url, wait_until="commit", timeout=remaining())
                        except Error as exc:
                            print(f"[trace reopen {type(exc).__name__}: {exc}", flush=True)
                        continue
                    if fallback:
                        return fallback, final_url, "publisher_preview"
                    return "", url, "navigation_failed"
                blank_at = None
                # Serializing the document is the slowest call here; while the
                # interstitial is up the title says enough, so content is only
                # reread every couple of seconds and the clicking stays brisk.
                if (
                    last_len < 60_000
                    and click and challenge_title(page)
                    and (content_at is None or time.monotonic() - content_at < 2)
                ):
                    observed = clicked or "access_challenge"
                    if challenge_at is None:
                        challenge_at = time.monotonic()
                    if restarts < 2 and time.monotonic() - challenge_at > 90:
                        challenge_at, clicked_at, previous = None, 0.0, None
                        restarts += 1
                        try:
                            page.goto(full_text_target(html, final_url),
                                      wait_until="commit", timeout=remaining())
                        except Error as exc:
                            print(f"[trace reload {type(exc).__name__}: {exc}", flush=True)
                        continue
                    if time.monotonic() - traced_at >= 15:
                        traced_at = time.monotonic()
                        print(
                            f"[trace {round(time.monotonic() - start, 1)} challenge "
                            f"{clicked or '-'} clicks={clicks} {final_url[:70]}",
                            flush=True,
                        )
                    if click and time.monotonic() - clicked_at >= CLICK_SPACING:
                        try:
                            reached = click_challenge(page)
                        except Error:
                            reached = ""
                        if reached:
                            clicked_at = time.monotonic()
                            clicks += 1
                            clicked = observed = f"access_challenge_clicked_{reached}"
                    page.wait_for_timeout(min(600, remaining()))
                    continue
                try:
                    html = page.content()
                except Error as exc:
                    if "page is navigating and changing the content" not in str(exc).lower():
                        raise
                    page.wait_for_timeout(min(150, remaining()))
                    continue
                if page.url != final_url:
                    continue
                html_url = final_url
                content_at, last_len = time.monotonic(), len(html)
                if len(html) > HTML_LIMIT:
                    return "", final_url, "page_too_large"
                if THROTTLE_MARK in html:
                    observed = "challenge_throttled"
                    if throttle_waits >= 2 and fallback:
                        return fallback, final_url, "publisher_preview"
                    throttle_waits += 1
                    page.wait_for_timeout(min(32_000, remaining()))
                    last_progress, previous = time.monotonic(), None
                    continue
                # The full classifier parses the document several times; on the
                # small interstitial its title already tells us everything, so
                # the poll stays quick enough to click at a human cadence.
                # A challenge page can be larger than the threshold (a whole
                # site shell is rendered under it); cleared pages of the same
                # publishers carry their own identity instead.
                interstitial = challenge_title(page) and "citation_doi" not in html
                if interstitial:
                    kind = "access_challenge"
                else:
                    kind = public_page_kind(html)
                if kind != "access_challenge":
                    challenge_at = None
                print(
                    f"[trace {round(time.monotonic() - start, 1)}] {kind} {len(html)} {final_url[:70]} clicks={clicks}",
                    flush=True,
                )
                if not click:
                    barrier = observed_access_barrier(html)
                    if barrier == "human_verification":
                        now = time.monotonic()
                        hostname = urlsplit(final_url).hostname
                        if verification_seen is None or verification_seen[0] != hostname:
                            verification_seen = hostname, now
                        if now - verification_seen[1] >= VERIFICATION_DWELL:
                            return visible_or(html), final_url, barrier
                        page.wait_for_timeout(min(400, remaining()))
                        continue
                    verification_seen = None
                    if barrier == "paywall" and not public_article_body(html):
                        return visible_or(html), final_url, barrier
                    if (kind == 'html' and urlsplit(final_url).hostname == 'sage.cnpereading.com'
                            and 'restricted-access_get-access' in html and access_options_at is None):
                        access_options_at = time.monotonic()
                        try:
                            # Read the options shown by the publisher's disclosure.
                            page.locator(SAGE_ACCESS_OPTIONS).first.press(
                                'Enter', timeout=min(1800, remaining()),
                            )
                        except Error:
                            pass
                    if access_options_at is not None and time.monotonic() - access_options_at < 4:
                        page.wait_for_timeout(min(250, remaining()))
                        continue
                if kind in {"paywall", "authentication_required", "rate_limited", "publisher_preview"}:
                    return html if kind in {"publisher_preview", "paywall"} else "", final_url, kind
                if kind == "access_challenge":
                    observed = clicked or kind
                    # Cloudflare needs about a minute to decide; a challenge that has
                    # not moved for much longer than that is restarted by a reload
                    # rather than clicked forever. The cookie jar keeps whatever
                    # Cloudflare already granted.
                    if challenge_at is None:
                        challenge_at = time.monotonic()
                    if restarts < 2 and time.monotonic() - challenge_at > 90:
                        restarts += 1
                        challenge_at = None
                        previous, clicked_at = None, 0.0
                        try:
                            page.goto(full_text_target(html, final_url),
                                      wait_until="commit", timeout=remaining())
                        except Error as exc:
                            print(f"[trace reload {type(exc).__name__}: {exc}", flush=True)
                        continue
                    # A real body is decisive, whatever the stale script tag
                    # says. Failing that, a settled title plus a page far larger
                    # than the interstitial means the challenge cleared onto a
                    # landing page that has no article body of its own.
                    body = "" if interstitial else public_article_body(html)
                    if body:
                        visible = page.evaluate(VISIBLE_JS, True)
                        if len(visible) <= HTML_LIMIT and public_article_body(visible):
                            return visible, final_url, "html"
                    elif len(html) > 50_000 and not interstitial and stable(html, bodyless(html)):
                        # A document stuck before its body was a response that
                        # got throttled mid-stream; the clearance cookie is set
                        # now, so a reload is cheap. Whatever was reached is
                        # kept in case the reload never gets further.
                        if bodyless(html):
                            fallback = visible_or(fallback)
                            fetched, text = refetch(html, final_url)
                            if text:
                                return text, fetched, "html"
                        if bodyless(html) and reloads < 2:
                            reloads += 1
                            settled_at = settled_len = previous = None
                            last_progress = time.monotonic()
                            clicked_at = 0.0
                            try:
                                page.goto(full_text_target(html, final_url),
                                          wait_until="commit", timeout=remaining())
                            except Error as exc:
                                print(f"[trace reload {type(exc).__name__}: {exc}", flush=True)
                            continue
                        visible = page.evaluate(VISIBLE_JS)
                        if len(visible) <= HTML_LIMIT:
                            # The stale script tag hides the page's real kind;
                            # the preview reader is what handles a cleared
                            # landing page without a body of its own.
                            return visible, final_url, "publisher_preview"
                    # The click keeps going while the title stays a challenge,
                    # even after the document has stopped growing.
                    if click and (settled_at is None or interstitial) and time.monotonic() - clicked_at >= CLICK_SPACING:
                        try:
                            reached = click_challenge(page)
                        except Error:
                            reached = ""
                        if reached:
                            # A dispatched click is progress even though the
                            # document text is unchanged.
                            clicked_at = time.monotonic()
                            clicks += 1
                            clicked = observed = f"access_challenge_clicked_{reached}"
                            last_progress, previous = clicked_at, None
                            page.wait_for_timeout(min(900, remaining()))
                            continue
                elif main_status.get(final_url, 200) >= 400:
                    observed = f"http_{main_status[final_url]}"
                elif kind in {"html", "dynamic_page"}:
                    # A script shell settles into the real page; from here it is
                    # treated like any rendered document.
                    # A banner usually loads after the document settles, so the
                    # look is repeated rather than taken once.
                    if time.monotonic() - consent_at >= 8:
                        consent_at = time.monotonic()
                        try:
                            label = accept_consent(page)
                        except Error:
                            label = ""
                        if label:
                            print(f"[consent] accepted {label}", flush=True)
                            page.wait_for_timeout(min(600, remaining()))
                            try:
                                html = page.content()
                            except Error:
                                pass
                    # Keep metadata while dropping invisible article descendants.
                    body = public_article_body(html)
                    if body:
                        visible = page.evaluate(VISIBLE_JS, True)
                        if len(visible) <= HTML_LIMIT and public_article_body(visible):
                            return visible, final_url, "html"
                    # A cleared publisher page can still be a stream that was
                    # cut before its body; that is what the click bought, so it
                    # is reloaded once and finally handed on for its preview.
                    if len(html) > 50_000 and stable(html, bodyless(html)):
                        if bodyless(html):
                            fallback = visible_or(fallback)
                            fetched, text = refetch(html, final_url)
                            if text:
                                return text, fetched, "html"
                        if bodyless(html) and reloads < 2:
                            reloads += 1
                            settled_at = settled_len = previous = None
                            last_progress = time.monotonic()
                            clicked_at = 0.0
                            try:
                                page.goto(full_text_target(html, final_url),
                                          wait_until="commit", timeout=remaining())
                            except Error as exc:
                                print(f"[trace reload {type(exc).__name__}: {exc}", flush=True)
                            continue
                        visible = visible_or(fallback)
                        if len(visible) <= HTML_LIMIT:
                            return visible, final_url, "publisher_preview"
                    observed = "render_timeout"
                else:
                    observed = "render_timeout"
                signature = (final_url, kind, len(html) // 256)
                if signature != previous:
                    last_progress, previous = time.monotonic(), signature
                # Past the challenge the publisher page keeps loading for a
                # while before a body exists, so the stall window is wider
                # whenever the click path is in use.
                if time.monotonic() - last_progress >= (25 if click else 8):
                    if not click and kind == "html" and main_status.get(final_url, 200) < 400:
                        return visible_or(html), final_url, "rendered_page"
                    break
                page.wait_for_timeout(min(250, remaining()))
            if (not click and verification_seen is not None and html_url == final_url == page.url
                    and observed_access_barrier(html) == "human_verification"):
                return html, final_url, "human_verification"
        finally:
            context.close()
    if (not click and html and html_url == final_url and verification_seen is None
            and kind == "html" and main_status.get(final_url, 200) < 400):
        return html, final_url, "rendered_page"
    if fallback and observed != "html":
        return fallback, final_url, "publisher_preview"
    if not click and html and html_url == final_url and observed == "access_challenge":
        return html, final_url, observed
    return "", final_url, observed


class RequestHandler(StreamRequestHandler):
    def handle(self):
        self.request.settimeout(3)
        try:
            request = json.loads(self.rfile.readline(4096))
            url = request["url"]
            parts = urlsplit(url)
            timeout = float(request["timeout"])
            click = bool(request.get("click"))
            if parts.scheme not in {"http", "https"} or not parts.hostname or parts.username is not None:
                raise ValueError("invalid browser URL")
            if not 0 < timeout <= (MAX_WAIT_CLICKED if click else MAX_WAIT):
                raise ValueError("invalid browser budget")
            if PROXY_SERVER and click:
                raise ValueError("proxy browser observes public access pages")
        except (OSError, ValueError, TypeError, KeyError):
            return
        if not self.server.browser_slot.acquire(blocking=False):
            result = ("", url, "browser_busy")
        else:
            try:
                result = render(url, timeout, click)
            except Exception as exc:
                print(f"Public Chromium navigation failed: {type(exc).__name__}: {exc}", flush=True)
                traceback.print_exc()
                result = ("", url, "navigation_failed")
            finally:
                self.server.browser_slot.release()
        try:
            self.wfile.write(json.dumps(dict(zip(("html", "url", "status"), result))).encode() + b"\n")
        except OSError:
            pass


if __name__ == "__main__":
    try:
        os.unlink(SOCKET_PATH)
    except FileNotFoundError:
        pass
    os.umask(0o007)
    with ThreadingUnixStreamServer(SOCKET_PATH, RequestHandler) as server:
        server.browser_slot = Lock()
        server.serve_forever()
