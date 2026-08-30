"""Small, dependency-free data model and conservative URL canonicalization."""

from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit


TRACKING_PARAMETERS = frozenset(
    {
        "fbclid",
        "gclid",
        "mc_cid",
        "mc_eid",
        "msclkid",
        "ref",
        "ref_src",
        "spm",
        "utm_campaign",
        "utm_content",
        "utm_medium",
        "utm_source",
        "utm_term",
    }
)


@dataclass(frozen=True)
class URLResult:
    """The canonical form and the reason a URL could not be canonicalized."""

    original: str
    value: str | None
    removed_parameters: tuple[str, ...] = ()
    error: str | None = None


@dataclass(frozen=True)
class Entry:
    """A URL plus enough source information to review it later."""

    source: str
    line: int
    title: str
    folder: str
    original_url: str


def normalize_url(raw: str) -> URLResult:
    """Normalize an HTTP(S) URL without fetching it or guessing page identity."""

    original = raw.strip()
    try:
        parts = urlsplit(original)
        hostname = parts.hostname
        port = parts.port
    except ValueError:
        return URLResult(original, None, error="invalid URL")

    if parts.scheme.lower() not in {"http", "https"}:
        return URLResult(original, None, error="unsupported scheme")
    if not hostname:
        return URLResult(original, None, error="missing hostname")
    if parts.username is not None or parts.password is not None:
        return URLResult(original, None, error="userinfo not allowed")

    scheme = parts.scheme.lower()
    host = hostname.lower().rstrip(".")
    if ":" in host and not host.startswith("["):
        host = f"[{host}]"
    default_port = (scheme == "http" and port == 80) or (scheme == "https" and port == 443)
    authority = host if port is None or default_port else f"{host}:{port}"
    path = parts.path or "/"

    kept: list[tuple[str, str]] = []
    removed: set[str] = set()
    for key, value in parse_qsl(parts.query, keep_blank_values=True):
        if key.lower() in TRACKING_PARAMETERS:
            removed.add(key)
        else:
            kept.append((key, value))
    kept.sort()

    return URLResult(
        original,
        urlunsplit((scheme, authority, path, urlencode(kept), "")),
        tuple(sorted(removed, key=str.lower)),
    )
