"""Read-only verification of WordPress frontend links."""
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit, urldefrag, unquote
from urllib.request import build_opener, HTTPRedirectHandler, Request
from urllib.error import HTTPError, URLError
import re


class Document(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.links, self.ids, self.page_ids = [], set(), set()
        self.nav_links, self.nav_depth = [], 0
        self.base = None
        self.not_found = False
        self.login_form = False
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"):
            self.ids.add(a["id"])
        if tag == "a" and a.get("name"):
            self.ids.add(a["name"])
        if tag in ("a", "area") and "href" in a:
            self.links.append(a["href"] or "")
            if self.nav_depth:
                self.nav_links.append(a["href"] or "")
        if tag == "nav":
            self.nav_depth += 1
        if tag == "input" and (a.get("type") or "").lower() == "password":
            self.login_form = True
        if tag == "base" and self.base is None:
            self.base = a.get("href")
        if tag == "body":
            self.not_found = "error404" in (a.get("class") or "").split()
            self.page_ids.update(re.findall(r"\b(?:page-id|postid)-(\d+)\b", a.get("class") or ""))

    def handle_endtag(self, tag):
        if tag == "nav":
            self.nav_depth = max(0, self.nav_depth - 1)


def inside(url, base):
    u, b = urlsplit(url), urlsplit(base)
    root = b.path.rstrip("/")
    path = unquote(u.path)
    return (u.scheme == b.scheme == "https" and u.netloc == b.netloc
            and not u.username and not u.password
            and chr(92) not in path and ".." not in path.split("/")
            and (path == root or path.startswith(root + "/")))


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def fetch(url, base):
    """Fetch only within the configured HTTPS site. Never follow login redirects."""
    opener = build_opener(NoRedirect())
    for _ in range(6):
        if not inside(url, base):
            return (0, url, "")
        try:
            with opener.open(Request(url, headers={"User-Agent": "CDM-Link-Verification/1"}), timeout=15) as r:
                body = r.read(5_000_001)
                if len(body) > 5_000_000:
                    return (0, url, "")
                return (r.status, url, body.decode(r.headers.get_content_charset() or "utf-8", "replace"))
        except HTTPError as e:
            if e.code in (301, 302, 303, 307, 308) and e.headers.get("Location"):
                dest = urljoin(url, e.headers["Location"])
                if "wp-login.php" in urlsplit(dest).path or "/login" in urlsplit(dest).path:
                    return (e.code, dest, "")
                url = dest
                continue
            return (e.code, url, "")
        except (URLError, OSError, ValueError):
            return (0, url, "")
    return (0, url, "")


def verify(base, pages, get, navigation=None):
    """pages maps published canonical URLs to IDs. get(url, base) is injectable."""
    cache, results = {}, []
    def load(url):
        url = urldefrag(url)[0]
        if url not in cache:
            status, final, html = get(url, base)
            cache[url] = status, final, Document(html)
        return cache[url]

    for source, expected in pages.items():
        status, final, doc = load(source)
        if (status != 200 or final != urldefrag(source)[0] or not inside(final, base)
                or doc.not_found or doc.login_form or doc.page_ids != {str(expected)}
                or not doc.links):
            results.append((source, source, "source_unverified"))
            continue
        if navigation is not None:
            expected_nav = navigation.get(source)
            actual_nav = {urljoin(urljoin(final, doc.base) if doc.base else final, h)
                          for h in doc.nav_links if h.strip()}
            if not expected_nav or not set(expected_nav) <= actual_nav:
                results.append((source, source, "navigation_incomplete"))
        for href in doc.links:
            if not href.strip():
                results.append((source, source, "empty_link"))
                continue
            target = urljoin(urljoin(final, doc.base) if doc.base else final, href)
            u = urlsplit(target)
            if u.scheme in ("mailto", "tel"):
                results.append((source, target, "non_http"))
                continue
            if not inside(target, base):
                results.append((source, target, "outside_scope"))
                continue
            code, dest, page = load(target)
            if code != 200 or not inside(dest, base):
                result = "http_error_or_redirect"
            elif page.login_form:
                result = "login_required"
            elif page.not_found:
                result = "soft_404"
            elif dest != urldefrag(target)[0]:
                result = "redirect_unverified"
            elif len(page.page_ids) != 1 or not page.page_ids <= {str(v) for v in pages.values()}:
                result = "identity_unverified"
            elif urldefrag(target)[0] not in pages:
                result = "destination_unregistered"
            elif page.page_ids != {str(pages[urldefrag(target)[0]])}:
                result = "wrong_page"
            elif u.fragment and unquote(u.fragment) not in page.ids:
                result = "missing_anchor"
            else:
                result = "ok"
            results.append((source, target, result))
    return results
