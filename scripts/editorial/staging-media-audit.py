"""Back up mapped staging proposals and classify media references using GET only."""
import argparse
from collections import Counter
import ctypes
from datetime import datetime, timezone
from hashlib import sha256
from http.client import HTTPSConnection
import json
import os
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit
from uuid import uuid4

from camalanca.staging import _verified_staging
from camalanca.staging_session import _unprotect_dpapi, load_staging_session

phase = "inizializzazione"


def protect(data):
    from ctypes import wintypes

    class Blob(ctypes.Structure):
        _fields_ = [("size", wintypes.DWORD), ("data", ctypes.POINTER(ctypes.c_ubyte))]

    source = (ctypes.c_ubyte * len(data)).from_buffer_copy(data)
    incoming, outgoing = Blob(len(data), source), Blob()
    crypt = ctypes.WinDLL("crypt32", use_last_error=True)
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    crypt.CryptProtectData.argtypes = [ctypes.POINTER(Blob), ctypes.c_wchar_p, ctypes.c_void_p,
                                      ctypes.c_void_p, ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(Blob)]
    crypt.CryptProtectData.restype = wintypes.BOOL
    kernel.LocalFree.argtypes = [ctypes.c_void_p]
    kernel.LocalFree.restype = ctypes.c_void_p
    if not crypt.CryptProtectData(ctypes.byref(incoming), None, None, None, None, 1, ctypes.byref(outgoing)):
        raise ValueError("Protezione DPAPI non riuscita.")
    try:
        return ctypes.string_at(outgoing.data, outgoing.size)
    finally:
        kernel.LocalFree(outgoing.data)


def classify(raw):
    urls = re.findall(r'https?://[^\s"\'<>\\)]+', raw)
    counts = Counter()
    for url in set(urls):
        parts = urlsplit(url.replace("&amp;", "&"))
        host = (parts.hostname or "").lower()
        path = parts.path.lower()
        if host in ("drive.google.com", "docs.google.com") or host.endswith(".googleusercontent.com"):
            counts["google_urls"] += 1
        elif "/wp-content/uploads/" in path:
            counts["wordpress_upload_urls"] += 1
        if path.endswith(".pdf"):
            counts["pdf_urls"] += 1
        if re.search(r"\.(jpg|jpeg|png|webp|gif|svg|avif)$", path):
            counts["image_urls"] += 1
    counts["drivehub_shortcodes"] = len(re.findall(r"\[drivehub\b", raw, re.I))
    counts["wordpress_image_blocks"] = len(re.findall(r"<!--\s*wp:image\b", raw, re.I))
    return dict(counts)


def main():
    global phase
    parser = argparse.ArgumentParser()
    parser.add_argument("--expected-site", required=True)
    parser.add_argument("--mapping", type=Path, required=True)
    args = parser.parse_args()
    index_path = Path(os.environ["CDM_SESSION_INDEX"]).resolve()
    repo = Path(__file__).resolve().parents[2]
    if index_path.is_relative_to(repo):
        raise ValueError("Indice non privato.")
    mapping_path = args.mapping.resolve()
    if mapping_path.is_relative_to(repo) or not mapping_path.is_file():
        raise ValueError("Mapping fuori dal registro.")
    mapping = json.loads(mapping_path.read_text(encoding="utf-8-sig"))
    keys = ("home", "association", "temporary_exhibition", "purocielo_history")
    target, credentials = load_staging_session(index_path, args.expected_site)
    phase = "identità staging"
    client = _verified_staging(target, credentials, HTTPSConnection)
    pages = {}
    summary = {}
    for key in keys:
        phase = "lettura e confronto pagina"
        item = mapping["Pages"][key]
        page_id = item["id"]
        if type(page_id) is not int or page_id < 1:
            raise ValueError("Identità pagina non valida.")
        page = client._get(f"/wp/v2/pages/{page_id}", {
            "context": "edit", "_fields": "id,status,modified_gmt,content,title,slug,parent,featured_media",
        }).body
        raw = page["content"]["raw"]
        digest = sha256(raw.encode("utf-8")).hexdigest()
        if page["id"] != page_id or page["status"] != "private":
            raise ValueError("Identità o stato della pagina non coerenti.")
        pages[key] = page
        summary[key] = {"revision": "matched" if digest == item["content_sha256"] else "conflict",
                        "references": classify(raw)}
    snapshot = {"utc": datetime.now(timezone.utc).isoformat(), "target": target.wordpress_url,
                "pages": pages, "mapping": mapping, "media_reference_counts": summary}
    phase = "protezione e verifica backup"
    encoded = json.dumps(snapshot, ensure_ascii=False).encode("utf-16-le")
    encrypted = protect(encoded)
    if _unprotect_dpapi(encrypted).encode("utf-16-le") != encoded:
        raise ValueError("Verifica del backup non riuscita.")
    phase = "scrittura backup privato"
    destination = mapping_path.parent / ("staging-media-audit-" + uuid4().hex + ".dpapi")
    with destination.open("xb") as stream:
        stream.write(encrypted)
        stream.flush()
        os.fsync(stream.fileno())
    if destination.read_bytes() != encrypted:
        raise ValueError("Rilettura del backup non riuscita.")
    print(json.dumps({"backup": "verified", "pages": summary, "live_writes": 0}))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"Verifica interrotta: {phase} ({type(error).__name__}).",
              file=sys.stderr)
        sys.exit(1)
