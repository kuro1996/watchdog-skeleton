"""Ingest: fetch halaman publik tanpa login dan tanpa session token.

Satu-satunya dependensi jaringan adalah urllib (stdlib). Timeout 5 detik,
retry 1x untuk kegagalan sementara. Tidak ada cookie, tidak ada header
otorisasi, tidak ada penyimpanan kredensial.
"""

from dataclasses import dataclass
import json
import urllib.error
import urllib.request

DEFAULT_TIMEOUT = 5
DEFAULT_RETRIES = 1
USER_AGENT = "WatchdogSkeleton/1.0 (report-only; +https://github.com/kuro1996/watchdog-skeleton)"


@dataclass
class FetchResult:
    url: str
    status: int | None
    body: str
    final_url: str | None = None
    error: str | None = None
    attempts: int = 1

    @property
    def ok(self):
        return self.error is None and self.status == 200


def fetch_page(url, timeout=DEFAULT_TIMEOUT, retries=DEFAULT_RETRIES,
               opener=None):
    """Ambil satu URL publik. Kembalikan FetchResult (tidak raise).

    `opener` (opsional) memungkinkan injeksi fake opener di tests.
    """
    attempts = 0
    last_error = None
    while attempts <= retries:
        attempts += 1
        try:
            request = urllib.request.Request(
                url, headers={"User-Agent": USER_AGENT}
            )
            open_fn = opener if opener is not None else urllib.request.urlopen
            with open_fn(request, timeout=timeout) as resp:
                raw = resp.read()
                charset = "utf-8"
                try:
                    content_type = resp.headers.get_content_charset()
                    if content_type:
                        charset = content_type
                except AttributeError:
                    pass
                body = raw.decode(charset, errors="replace")
                return FetchResult(
                    url=url,
                    status=getattr(resp, "status", 200),
                    body=body,
                    final_url=getattr(resp, "url", url),
                    attempts=attempts,
                )
        except urllib.error.HTTPError as err:
            # 4xx: tidak ada gunanya retry. 5xx: coba sekali lagi.
            last_error = "HTTP %s" % err.code
            if err.code < 500 or attempts > retries:
                return FetchResult(url=url, status=err.code, body="",
                                   error=last_error, attempts=attempts)
        except (urllib.error.URLError, TimeoutError, OSError) as err:
            last_error = "%s: %s" % (type(err).__name__, err)
            if attempts > retries:
                break
    return FetchResult(url=url, status=None, body="", error=last_error,
                       attempts=attempts)


def fetch_json(url, timeout=DEFAULT_TIMEOUT, retries=DEFAULT_RETRIES,
               opener=None):
    """Ambil URL dan parse body sebagai JSON.

    Kembalikan (data, FetchResult). Bila body bukan JSON valid, data None
    dan FetchResult.error berisi alasannya.
    """
    result = fetch_page(url, timeout=timeout, retries=retries, opener=opener)
    if not result.ok:
        return None, result
    try:
        data = json.loads(result.body)
    except json.JSONDecodeError as err:
        result.error = "invalid JSON: %s" % err
        return None, result
    return data, result
