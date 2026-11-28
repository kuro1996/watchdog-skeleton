"""Verify: cek generik atas halaman publik.

Tiga cek (SPEC §3):
1. liveness — HTTP 200 + konten bermakna.
2. klaim angka — angka yang diklaim sumber muncul di halaman.
3. sumber resmi — URL berada di domain resmi yang terdaftar.

Hasil tiap cek: PASS / FAIL / STALE + bukti teks.
- STALE = pembacaan gagal (fetch error / timeout), BUKAN "habis"/"tutup".
- FAIL = halaman terbaca tapi tidak memenuhi cek.
"""

from dataclasses import dataclass
import re
from urllib.parse import urlparse

from ..ingest.fetch import FetchResult

MIN_MEANINGFUL_CHARS = 100
ERROR_MARKERS = (
    "page not found",
    "404 not found",
    "this page does not exist",
    "service unavailable",
    "bad gateway",
    "gateway timeout",
)

_NUMBER_RE = re.compile(r"\d+(?:[.,]\d+)?")


@dataclass
class CheckResult:
    name: str
    outcome: str  # PASS | FAIL | STALE
    evidence: str
    checked_at: str

    def to_dict(self):
        return {
            "name": self.name,
            "outcome": self.outcome,
            "evidence": self.evidence,
            "checked_at": self.checked_at,
        }


def _visible_text(html):
    """Ambil teks kasar dari HTML (buang tag + script/style)."""
    text = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", html)
    text = re.sub(r"(?s)<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def check_liveness(result, checked_at):
    """Cek 1: HTTP 200 + konten bermakna."""
    if result.error is not None or result.status is None:
        return CheckResult(
            name="liveness",
            outcome="STALE",
            evidence="fetch gagal: %s" % (result.error or "unknown"),
            checked_at=checked_at,
        )
    if result.status != 200:
        return CheckResult(
            name="liveness",
            outcome="FAIL",
            evidence="HTTP %s (bukan 200)" % result.status,
            checked_at=checked_at,
        )
    visible = _visible_text(result.body)
    lowered = visible.lower()
    for marker in ERROR_MARKERS:
        if marker in lowered:
            return CheckResult(
                name="liveness",
                outcome="FAIL",
                evidence="halaman memuat penanda error: %r" % marker,
                checked_at=checked_at,
            )
    if len(visible) < MIN_MEANINGFUL_CHARS:
        return CheckResult(
            name="liveness",
            outcome="FAIL",
            evidence="konten terlalu tipis (%d karakter terlihat)" % len(visible),
            checked_at=checked_at,
        )
    return CheckResult(
        name="liveness",
        outcome="PASS",
        evidence="HTTP 200, %d karakter konten terlihat" % len(visible),
        checked_at=checked_at,
    )


def _numbers_in(text):
    found = set()
    for raw in _NUMBER_RE.findall(text):
        try:
            found.add(float(raw.replace(",", ".")))
        except ValueError:
            continue
    return found


def check_claim_number(page_text, claimed, checked_at, label="klaim"):
    """Cek 2: angka yang diklaim muncul di halaman.

    `claimed` boleh str ("0.3") atau angka. Perbandingan toleran
    (pembulatan float diabaikan). claimed None -> STALE (tidak ada klaim
    untuk dicocokkan, bukan tebakan).
    """
    if claimed is None or (isinstance(claimed, str) and not claimed.strip()):
        return CheckResult(
            name="claim_number",
            outcome="STALE",
            evidence="%s tidak dipublikasikan di sumber" % label,
            checked_at=checked_at,
        )
    try:
        target = float(str(claimed).replace(",", "."))
    except ValueError:
        return CheckResult(
            name="claim_number",
            outcome="STALE",
            evidence="%s bukan angka yang bisa dicocokkan: %r" % (label, claimed),
            checked_at=checked_at,
        )
    visible = _visible_text(page_text) if "<" in page_text else page_text
    numbers = _numbers_in(visible)
    for value in numbers:
        if abs(value - target) <= max(1e-9, abs(target) * 1e-9):
            return CheckResult(
                name="claim_number",
                outcome="PASS",
                evidence="%s %s ditemukan di halaman" % (label, claimed),
                checked_at=checked_at,
            )
    return CheckResult(
        name="claim_number",
        outcome="FAIL",
        evidence="%s %s TIDAK ditemukan di halaman" % (label, claimed),
        checked_at=checked_at,
    )


def check_official_source(url, official_domains, checked_at):
    """Cek 3: host URL cocok dengan salah satu domain resmi."""
    if not url:
        return CheckResult(
            name="official_source",
            outcome="STALE",
            evidence="tidak ada URL untuk diperiksa",
            checked_at=checked_at,
        )
    host = (urlparse(url).hostname or "").lower()
    for domain in official_domains or []:
        domain = domain.lower().strip()
        if host == domain or host.endswith("." + domain):
            return CheckResult(
                name="official_source",
                outcome="PASS",
                evidence="host %s cocok dengan domain resmi %s" % (host, domain),
                checked_at=checked_at,
            )
    return CheckResult(
        name="official_source",
        outcome="FAIL",
        evidence="host %s tidak ada di daftar domain resmi %s"
        % (host, list(official_domains or [])),
        checked_at=checked_at,
    )


def run_checks(url, fetch_result, claimed_numbers, official_domains,
               checked_at):
    """Jalankan ketiga cek generik; kembalikan list CheckResult."""
    results = [check_liveness(fetch_result, checked_at)]
    body = fetch_result.body if fetch_result is not None else ""
    for label, claimed in (claimed_numbers or {}).items():
        results.append(check_claim_number(body, claimed, checked_at, label))
    results.append(check_official_source(url, official_domains, checked_at))
    return results


def worst_outcome(checks):
    """Ringkasan: FAIL mengalahkan STALE, STALE mengalahkan PASS."""
    outcomes = [c.outcome for c in checks]
    if "FAIL" in outcomes:
        return "FAIL"
    if "STALE" in outcomes:
        return "STALE"
    return "PASS"
