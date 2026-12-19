"""Load a pinned staging target and a Windows DPAPI PSCredential."""
import ctypes
import os
from pathlib import Path
import re
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET

from .client import ClientError, Target, checked_url, origin, read_json

_NS = "{http://schemas.microsoft.com/powershell/2004/04}"


def _unprotect_dpapi(encrypted):
    if os.name != "nt":
        raise ClientError("Custodia DPAPI Windows non disponibile.")
    from ctypes import wintypes

    class Blob(ctypes.Structure):
        _fields_ = [("size", wintypes.DWORD), ("data", ctypes.POINTER(ctypes.c_ubyte))]

    source = (ctypes.c_ubyte * len(encrypted)).from_buffer_copy(encrypted)
    incoming, outgoing = Blob(len(encrypted), source), Blob()
    crypt = ctypes.WinDLL("crypt32", use_last_error=True)
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    crypt.CryptUnprotectData.argtypes = [ctypes.POINTER(Blob), ctypes.c_void_p, ctypes.c_void_p,
                                       ctypes.c_void_p, ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(Blob)]
    crypt.CryptUnprotectData.restype = wintypes.BOOL
    kernel.LocalFree.argtypes = [ctypes.c_void_p]
    kernel.LocalFree.restype = ctypes.c_void_p
    if not crypt.CryptUnprotectData(ctypes.byref(incoming), None, None, None, None, 1, ctypes.byref(outgoing)):
        raise ClientError("Importazione DPAPI non riuscita.")
    try:
        return ctypes.string_at(outgoing.data, outgoing.size).decode("utf-16-le")
    finally:
        ctypes.memset(outgoing.data, 0, outgoing.size)
        kernel.LocalFree(outgoing.data)


def read_dpapi_credential(path, *, unprotect=_unprotect_dpapi):
    try:
        with Path(path).open("rb") as stream:
            raw = stream.read(64_001)
        if len(raw) > 64_000 or b"<!DOCTYPE" in raw.upper():
            raise ValueError()
        root = ET.fromstring(raw)
        objects = root.findall(f".//{_NS}Obj")
        credentials = [obj for obj in objects if obj.findtext(f"{_NS}TN/{_NS}T") ==
                       "System.Management.Automation.PSCredential"]
        if len(credentials) != 1:
            raise ValueError()
        members = credentials[0].find(f"{_NS}MS")
        if members is None:
            members = credentials[0].find(f"{_NS}Props")
        if members is None:
            raise ValueError()
        names = [e.text for e in members if e.tag == _NS + "S" and e.get("N") == "UserName"]
        passwords = [e.text for e in members if e.tag == _NS + "SS" and e.get("N") == "Password"]
        if (len(names) != 1 or not names[0] or len(passwords) != 1 or not passwords[0]
                or not re.fullmatch(r"(?:[0-9a-fA-F]{2})+", passwords[0])):
            raise ValueError()
        return names[0], unprotect(bytes.fromhex(passwords[0]))
    except (OSError, ValueError, TypeError, ET.ParseError, UnicodeError):
        raise ClientError("Credenziale DPAPI non leggibile.") from None


def load_staging_session(path, expected_site):
    try:
        pinned = checked_url(expected_site)
        index = read_json(Path(path), 1_000_000)
        target = index["target"]
        site = checked_url(target["expected_site_base"])
        origin_url = checked_url(target["expected_origin"])
        if (target["environment"] != "staging" or not urlsplit(site).path or site != pinned
                or urlsplit(origin_url).path or origin(site) != origin(origin_url)):
            raise ValueError()
        credential = Path(index["local_files"]["credential"])
        if not credential.is_absolute() or not credential.is_file():
            raise ValueError()
        configured = Target(site, site, site + "/wp-json", origin_url)
    except (OSError, ValueError, TypeError, KeyError, RecursionError, ClientError):
        raise ClientError("Indice staging o destinazione fissata non validi.") from None
    return configured, lambda: read_dpapi_credential(credential)
