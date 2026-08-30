"""Opt-in, bounded HTTP auditing for normalized URLs."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from http.client import HTTPMessage
from typing import Callable
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

from .model import Entry, normalize_url


@dataclass(frozen=True)
class FetchResult:
    http_status: int
    final_url: str
    redirects: int


Fetcher = Callable[[str, float], FetchResult]


class _RedirectLimit(HTTPRedirectHandler):
    def __init__(self, maximum: int = 5) -> None:
        super().__init__()
        self.maximum = maximum
        self.count = 0

    def redirect_request(
        self,
        req: Request,
        fp: object,
        code: int,
        msg: str,
        headers: HTTPMessage,
        newurl: str,
    ) -> Request | None:
        if self.count >= self.maximum:
            raise HTTPError(req.full_url, 310, "redirect limit exceeded", headers, fp)
        self.count += 1
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _fetch(url: str, timeout: float) -> FetchResult:
    handler = _RedirectLimit()
    opener = build_opener(handler)
    request = Request(url, method="HEAD", headers={"User-Agent": "linkcensus/0.1.0"})
    try:
        response = opener.open(request, timeout=timeout)
    except HTTPError as error:
        if error.code not in {405, 501}:
            return FetchResult(error.code, error.geturl(), handler.count)
        request = Request(url, method="GET", headers={"Range": "bytes=0-0", "User-Agent": "linkcensus/0.1.0"})
        try:
            response = opener.open(request, timeout=timeout)
        except HTTPError as fallback_error:
            return FetchResult(fallback_error.code, fallback_error.geturl(), handler.count)
    with response:
        response.read(1)
        return FetchResult(response.status, response.geturl(), handler.count)


def _audit_one(index: int, entry: Entry, timeout: float, fetcher: Fetcher) -> tuple[int, dict[str, object] | None]:
    normalized = normalize_url(entry.original_url)
    if normalized.value is None:
        return index, None
    try:
        result = fetcher(normalized.value, timeout)
    except HTTPError as error:
        return index, {
            "status": "http_error",
            "http_status": error.code,
            "final_url": error.geturl(),
            "redirects": 0,
            "error": f"HTTP {error.code}",
        }
    except (TimeoutError, URLError, OSError) as error:
        return index, {
            "status": "network_error",
            "http_status": None,
            "final_url": None,
            "redirects": 0,
            "error": str(error),
        }
    status = "ok" if 200 <= result.http_status < 400 else "http_error"
    return index, {
        "status": status,
        "http_status": result.http_status,
        "final_url": result.final_url,
        "redirects": result.redirects,
        "error": None if status == "ok" else f"HTTP {result.http_status}",
    }


def audit_entries(
    entries: list[Entry],
    *,
    timeout: float = 8.0,
    workers: int = 4,
    fetcher: Fetcher | None = None,
) -> dict[int, dict[str, object]]:
    """Audit valid entries concurrently, preserving report index ordering."""

    if not 0.1 <= timeout <= 60:
        raise ValueError("timeout must be between 0.1 and 60 seconds")
    if not 1 <= workers <= 16:
        raise ValueError("workers must be between 1 and 16")
    selected_fetcher = fetcher or _fetch
    results: dict[int, dict[str, object]] = {}
    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = [executor.submit(_audit_one, index, entry, timeout, selected_fetcher) for index, entry in enumerate(entries)]
        for future in futures:
            index, result = future.result()
            if result is not None:
                results[index] = result
    return results
