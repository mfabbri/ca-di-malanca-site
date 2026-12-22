"""Read-only, bounded HTTP routing traces for staging diagnostics."""
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlencode, urljoin, urlsplit, urlunsplit
from urllib.request import build_opener, Request

from .link_verification import Document, NoRedirect, inside


def redact_url(url):
    try:
        u = urlsplit(url)
        query = parse_qs(u.query)
        allowed = {}
        for key in ("page_id", "preview"):
            values = query.get(key, [])
            if values and (all(v.isdigit() for v in values) if key == "page_id"
                           else all(v in ("true", "false") for v in values)):
                allowed[key] = values
        return urlunsplit((u.scheme, u.hostname or "", u.path, urlencode(allowed, doseq=True), ""))
    except ValueError:
        return "[redacted]"


def request_once(url):
    opener = build_opener(NoRedirect())
    try:
        response = opener.open(Request(url, headers={"User-Agent": "CDM-Routing-Diagnostics/1"}), timeout=15)
    except HTTPError as exc:
        response = exc
    with response:
        body = response.read(500_001)
        if len(body) > 500_000:
            return 0, None, ""
        return response.status, response.headers.get("Location"), body.decode("utf-8", "replace")


def trace(url, base, request=request_once):
    """Report each hop without cookies, response bodies, or unapproved query values."""
    hops, seen = [], set()
    for _ in range(6):
        if not inside(url, base):
            return {"outcome": "outside_scope", "hops": hops}
        if url in seen:
            return {"outcome": "redirect_loop", "hops": hops}
        seen.add(url)
        try:
            status, location, body = request(url)
        except (URLError, OSError, ValueError):
            return {"outcome": "transport_error", "hops": hops}
        doc = Document(body)
        hop = {"url": redact_url(url), "status": status, "page_ids": sorted(doc.page_ids),
               "login_form": doc.login_form, "not_found": doc.not_found}
        hops.append(hop)
        if status in (301, 302, 303, 307, 308) and location:
            url = urljoin(url, location)
            hop["location"] = redact_url(url)
            continue
        outcome = ("login_required" if doc.login_form else "not_found" if status == 404 or doc.not_found
                   else "page_identified" if status == 200 and doc.page_ids else "unverified")
        return {"outcome": outcome, "hops": hops}
    return {"outcome": "redirect_limit", "hops": hops}
