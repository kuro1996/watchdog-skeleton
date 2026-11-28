"""Mesin rubrik config-driven (SPEC §4.3).

Rubrik faucet (total 100): Grant 25, Access 20, Reliability 25,
Transparency 15, Freshness 15.
Rubrik bounty (total 100): Free-to-submit 30, No-KYC 20, Scope 20,
Payout 15, Liveness 15.

Pita verdict: total >= ok_min (70) -> OK; >= caution_min (40) -> CAUTION;
di bawah itu -> AVOID.
Hard-fail (menang atas total): klaim "gratis" tapi ternyata berbayar, atau
klaim grant tapi tidak memberi apa-apa -> AVOID apa pun totalnya.
Data hilang -> NEEDS HUMAN, bukan tebakan.

Bobot dan pita dibaca dari konfigurasi domain (domains/*.yaml); fungsi
penilai per komponen menerima evidence dict dan mengembalikan
(skor, missing: bool).
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone

FRESHNESS_FULL_HOURS = 24
FRESHNESS_HALF_HOURS = 72


@dataclass
class ScoreResult:
    domain: str
    components: dict
    total: int
    verdict: str
    missing: list = field(default_factory=list)
    hard_fail: str | None = None

    def to_dict(self):
        return {
            "domain": self.domain,
            "components": dict(self.components),
            "total": self.total,
            "verdict": self.verdict,
            "missing": list(self.missing),
            "hard_fail": self.hard_fail,
        }


def _parse_time(value):
    """Parse ISO-8601 ke datetime aware; None bila gagal."""
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def _age_hours(checked_at, now):
    checked = _parse_time(checked_at)
    moment = _parse_time(now) or datetime.now(timezone.utc)
    if checked is None:
        return None
    return (moment - checked).total_seconds() / 3600.0


# ---------------------------------------------------------------------------
# Penilai komponen faucet
# ---------------------------------------------------------------------------

def _score_grant(evidence):
    """Grant 25: nilai grant dipublikasikan dan > 0."""
    if evidence.get("grant_published") is None and evidence.get("grant") is None:
        return 0, True
    grant = evidence.get("grant")
    if grant is None:
        # Grant dinyatakan tidak dipublikasikan: data ada, skor 0.
        return 0, False
    try:
        value = float(grant)
    except (TypeError, ValueError):
        return 0, True
    if value > 0:
        return 25, False
    return 0, False


def _score_access(evidence):
    """Access 20: tanpa paywall/KYC/pembayaran = penuh.

    Wallet-connect saja (tanpa bayar) masih gratis -> 10.
    """
    paywall = evidence.get("requires_paywall")
    kyc = evidence.get("requires_kyc")
    payment = evidence.get("requires_payment")
    wallet = evidence.get("requires_wallet_connect")
    if paywall is None and kyc is None and payment is None:
        return 0, True
    if payment or paywall or kyc:
        return 0, False
    if wallet:
        return 10, False
    return 20, False


def _score_reliability(evidence):
    """Reliability 25: live, tanpa 429, cooldown jujur."""
    live = evidence.get("live")
    if live is None:
        return 0, True
    if not live:
        return 0, False
    if evidence.get("rate_limited"):
        return 10, False
    if evidence.get("cooldown_honest") is False:
        return 10, False
    return 25, False


def _score_transparency(evidence):
    """Transparency 15: aturan dipublikasikan."""
    rules = evidence.get("rules_published")
    if rules is None:
        return 0, True
    if rules is True:
        return 15, False
    if rules == "partial":
        return 7, False
    return 0, False


def _score_freshness(evidence):
    """Freshness 15: dicek < 24 jam = penuh, menurun setelahnya."""
    age = _age_hours(evidence.get("checked_at"), evidence.get("now"))
    if age is None:
        return 0, True
    if age < FRESHNESS_FULL_HOURS:
        return 15, False
    if age < FRESHNESS_HALF_HOURS:
        return 8, False
    return 0, False


# ---------------------------------------------------------------------------
# Penilai komponen bounty
# ---------------------------------------------------------------------------

def _score_free_to_submit(evidence):
    """Free-to-submit 30: fee 0 = penuh; fee > 0 = 0."""
    fee = evidence.get("submit_fee")
    if fee is None:
        return 0, True
    try:
        value = float(fee)
    except (TypeError, ValueError):
        return 0, True
    return (30, False) if value == 0 else (0, False)


def _score_no_kyc(evidence):
    """No-KYC 20: kyc_required False = penuh; True = 0; null = hilang."""
    kyc = evidence.get("kyc_required")
    if kyc is None:
        return 0, True
    return (0, False) if kyc else (20, False)


def _score_scope(evidence):
    """Scope clarity 20: clear = penuh, partial = 10, none = 0."""
    clarity = evidence.get("scope_clarity")
    if clarity is None:
        return 0, True
    if clarity == "clear":
        return 20, False
    if clarity == "partial":
        return 10, False
    return 0, False


def _score_payout(evidence):
    """Payout clarity 15: mata uang + maks + aturan = penuh."""
    clarity = evidence.get("payout_clarity")
    if clarity is None:
        return 0, True
    if clarity == "clear":
        return 15, False
    if clarity == "partial":
        return 7, False
    return 0, False


def _score_liveness(evidence):
    """Liveness 15: program buka dan tenggat masih berlaku."""
    status = evidence.get("status")
    if status is None:
        return 0, True
    if status in ("CLOSED", "PAUSED"):
        return 0, False
    if status != "OPEN":
        return 0, True
    deadline = _parse_time(evidence.get("deadline"))
    now = _parse_time(evidence.get("now")) or datetime.now(timezone.utc)
    if deadline is not None and deadline < now:
        return 0, False
    if deadline is None:
        return 7, False
    return 15, False


_FAUCET_SCORERS = {
    "grant": _score_grant,
    "access": _score_access,
    "reliability": _score_reliability,
    "transparency": _score_transparency,
    "freshness": _score_freshness,
}

_BOUNTY_SCORERS = {
    "free_to_submit": _score_free_to_submit,
    "no_kyc": _score_no_kyc,
    "scope": _score_scope,
    "payout": _score_payout,
    "liveness": _score_liveness,
}

_SCORERS = {"faucet": _FAUCET_SCORERS, "bounty": _BOUNTY_SCORERS}


# ---------------------------------------------------------------------------
# Hard-fail + verdict
# ---------------------------------------------------------------------------

def _hard_fail_reason(domain, evidence):
    """Kembalikan alasan hard-fail atau None.

    - Klaim gratis tapi ternyata berbayar.
    - Klaim grant tapi tidak memberi apa-apa.
    """
    if evidence.get("claims_free") and evidence.get("actually_paid"):
        return "claimed free but actually paid"
    if domain == "faucet" and evidence.get("claims_grant"):
        if evidence.get("actually_gives") is False:
            return "claimed grant but gives nothing"
    return None


def score_item(domain, evidence, config):
    """Nilai satu item dari evidence dict + konfigurasi domain.

    `config` adalah dict hasil load_domain_config (bobot + pita verdict
    diambil dari sana; komponen yang tidak ada bobotnya diabaikan).
    """
    from .config import rubric_weights, verdict_bands

    weights = rubric_weights(config)
    bands = verdict_bands(config)
    scorers = _SCORERS.get(domain)
    if scorers is None:
        raise ValueError("domain rubrik tidak dikenal: %s" % domain)

    components = {}
    missing = []
    for name, weight in weights.items():
        scorer = scorers.get(name)
        if scorer is None:
            raise ValueError("tidak ada penilai komponen %r domain %s" % (name, domain))
        raw, is_missing = scorer(evidence)
        # Bobot config mengikat: skala skor mentah ke bobot bila berbeda.
        full = _full_mark(name, domain)
        scaled = round(raw * weight / full) if full != weight else raw
        components[name] = scaled
        if is_missing:
            missing.append(name)

    total = sum(components.values())
    hard_fail = _hard_fail_reason(domain, evidence)

    if hard_fail:
        verdict = "AVOID"
    elif missing:
        verdict = "NEEDS HUMAN"
    elif total >= bands["ok_min"]:
        verdict = "OK"
    elif total >= bands["caution_min"]:
        verdict = "CAUTION"
    else:
        verdict = "AVOID"

    # SPEC §4.2: program bounty berbayar verdict-nya maksimal CAUTION,
    # sekalipun totalnya mencapai pita OK.
    if domain == "bounty" and verdict == "OK":
        try:
            if float(evidence.get("submit_fee") or 0) > 0:
                verdict = "CAUTION"
        except (TypeError, ValueError):
            pass

    return ScoreResult(
        domain=domain,
        components=components,
        total=total,
        verdict=verdict,
        missing=missing,
        hard_fail=hard_fail,
    )


def _full_mark(component, domain):
    """Skor penuh bawaan tiap komponen (sesuai SPEC §4.3)."""
    full = {
        "faucet": {
            "grant": 25,
            "access": 20,
            "reliability": 25,
            "transparency": 15,
            "freshness": 15,
        },
        "bounty": {
            "free_to_submit": 30,
            "no_kyc": 20,
            "scope": 20,
            "payout": 15,
            "liveness": 15,
        },
    }
    return full[domain][component]
