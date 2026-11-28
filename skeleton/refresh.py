"""Refresh: regenerasi data/*.json dari sumber live (SPEC §4.1/§4.2, §6).

Membaca domains/*.yaml (daftar sumber + rubrik), fetch tiap sumber,
menjalankan cek verify, menghitung skor rubrik, lalu menulis
data/faucets.json + data/bounties.json — HANYA bila isinya berubah.

Aturan kejujuran:
- Fetch gagal -> item jadi STALE, checked_at TERAKHIR dipertahankan,
  skor dan bukti lama tidak ditimpa.
- Data yang tidak bisa dibuktikan dari GET publik tidak ditebak:
  `cooldown_honest` hanya True bila angka cooldown muncul di halaman;
  `actually_paid` hanya bisa True dari bukti manual (data worker).
- Tidak ada mint/claim/jual/sign/connect-wallet di sini.

Usage:
    python3 -m skeleton.refresh [--root DIR] [--domain faucet|bounty]
"""

import argparse
import json
import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from skeleton.ingest.fetch import fetch_page  # noqa: E402
from skeleton.score.config import (  # noqa: E402
    load_domain_config,
    rubric_weights,
    verdict_bands,
)
from skeleton.score.rubric import score_item  # noqa: E402
from skeleton.store import db as store_db  # noqa: E402
from skeleton.verify.checks import (  # noqa: E402
    check_claim_number,
    check_liveness,
    check_official_source,
)

DATA_FILES = {"faucet": "faucets.json", "bounty": "bounties.json"}
GENERATOR = "skeleton/refresh.py"


def _now_iso():
    return datetime.now(timezone.utc).isoformat()


def _load_dataset(root, filename):
    path = os.path.join(root, "data", filename)
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        if isinstance(data, dict) and isinstance(data.get("items"), list):
            return data
    except (OSError, ValueError):
        pass
    return {"generated_at": None, "generator": GENERATOR, "items": []}


def _write_if_changed(path, data):
    """Tulis file hanya bila isi berubah. Kembalikan True bila ditulis."""
    new_text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    try:
        with open(path, encoding="utf-8") as fh:
            if fh.read() == new_text:
                return False
    except OSError:
        pass
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(new_text)
    return True


def _requires_flags(requires):
    """Turunkan flag akses dari daftar `requires` (teks bebas)."""
    joined = " ".join(requires or []).lower()
    return {
        "requires_paywall": any(w in joined for w in ("bayar", "payment", "deposit", "paywall")),
        "requires_kyc": "kyc" in joined,
        "requires_payment": any(w in joined for w in ("bayar", "payment", "deposit")),
        "requires_wallet_connect": any(
            w in joined for w in ("wallet connect", "connect wallet", "hubungkan dompet")
        ),
    }


def _cooldown_hours(cooldown_seconds):
    if cooldown_seconds is None:
        return None
    try:
        return float(cooldown_seconds) / 3600.0
    except (TypeError, ValueError):
        return None


def _verdict_for_total(total, bands, domain, submit_fee, hard_fail):
    """Verdict dari total + pita (cerminan score_item, tanpa missing)."""
    if hard_fail:
        return "AVOID"
    if total >= bands["ok_min"]:
        verdict = "OK"
    elif total >= bands["caution_min"]:
        verdict = "CAUTION"
    else:
        verdict = "AVOID"
    if domain == "bounty" and verdict == "OK":
        try:
            if float(submit_fee or 0) > 0:
                verdict = "CAUTION"
        except (TypeError, ValueError):
            pass
    return verdict


def _preserve_verified_score(scored, previous, config, domain, source=None):
    """Pertahankan skor komponen terverifikasi peneliti.

    Alasan (keputusan koordinator 28 Nov 2026): penilai mesin bersifat
    kasar/biner (grant berapa pun > 0 -> 25 penuh; live -> 25 penuh),
    sehingga 4 dari 7 faucet terverifikasi akan menjadi 100/100 yang
    tidak membedakan apa-apa. Skor peneliti mengodekan penilaian nyata
    (tangga ukuran grant, gesekan akses, observasi reliabilitas) dengan
    bukti di docs/EVIDENCE-*.md. Refresh hanya memperbarui freshness
    (baru dicek = penuh 15) dan verdict dari total yang dipertahankan.
    Bila item belum pernah terverifikasi (tanpa skor lengkap) atau
    verdict sebelumnya NEEDS HUMAN, pakai skor mesin apa adanya.
    Pengecualian: bila fakta material berubah di sumber (grant, fee,
    KYC), JANGAN pertahankan — skor mesin yang berlaku, supaya fee
    yang baru muncul tidak tersembunyi di balik skor lama.
    """
    if not previous or not isinstance(previous.get("score"), dict):
        return scored
    weights = rubric_weights(config)
    prev = previous["score"]
    if any(k not in prev for k in weights):
        return scored
    if previous.get("verdict") == "NEEDS HUMAN":
        return scored
    if source is not None:
        if domain == "faucet":
            if source.get("grant") != previous.get("grant"):
                return scored
        elif domain == "bounty":
            if (source.get("submit_fee") != previous.get("submit_fee")
                    or source.get("kyc_required")
                    != previous.get("kyc_required")):
                return scored
    components = {k: prev[k] for k in weights}
    if "freshness" in components:
        components["freshness"] = 15  # baru saja diverifikasi
    total = sum(components.values())
    fee = previous.get("submit_fee") if domain == "bounty" else 0
    scored.components = components
    scored.total = total
    scored.verdict = _verdict_for_total(
        total, verdict_bands(config), domain, fee, scored.hard_fail)
    return scored


def _thin_content_note(checks, result, previous, live_statuses):
    """Kembalikan (status_yang_dipertahankan, catatan) bila halaman HTTP 200
    tapi konten terlalu tipis untuk crawl (kemungkinan JS-gated).

    Halaman seperti itu TIDAK boleh dinyatakan DOWN hanya karena crawl
    tidak bisa membaca isinya — status terakhir yang terverifikasi
    dipertahankan dengan catatan jujur. Tanpa item sebelumnya, kembalikan
    (None, None) sehingga status jatuh ke STALE/DOWN biasa.
    """
    if result.status != 200 or not checks:
        return None, None
    live = checks[0]
    if live.name != "liveness" or "terlalu tipis" not in live.evidence:
        return None, None
    if previous and previous.get("status") in live_statuses:
        note = ("konten terlalu tipis untuk crawl (kemungkinan JS-gated); "
                "status dipertahankan dari verifikasi terakhir")
        return previous["status"], note
    return None, None


def _carry_human_evidence(evidence, previous):
    """Bawa bukti manual peneliti ke depan sebagai `human_observed`.

    Bukti manual hanya ada di dataset awal (teks bebas peneliti). Bukti
    hasil refresh selalu berformat ringkasan cek ("liveness=PASS ..."),
    jadi hanya teks yang BUKAN ringkasan cek yang dibawa — dan bila
    `human_observed` sudah ada, teruskan apa adanya. Dengan begitu
    refresh kedua yang tidak mengubah apa-apa benar-benar tidak menulis
    file (idempotent).
    """
    if not previous or not isinstance(previous.get("evidence"), dict):
        return
    prev_ev = previous["evidence"]
    human = prev_ev.get("human_observed")
    if not human:
        observed = prev_ev.get("observed") or ""
        if observed and "liveness=" not in observed:
            human = observed
    if human:
        evidence["human_observed"] = human


def _evidence_from_checks(url, checks, checked_at):
    observed = "; ".join(
        "%s=%s (%s)" % (c.name, c.outcome, c.evidence) for c in checks
    )
    return {"url": url, "checked_at": checked_at, "observed": observed}


def _build_faucet_item(source, config, result, checked_at, previous):
    """Bangun item faucet dari sumber + hasil fetch. `previous` = item lama."""
    checks = []
    official_domains = source.get("official_domains") or config.get(
        "official_domains", []
    )
    checks.append(check_liveness(result, checked_at))
    checks.append(check_official_source(
        source["url"], official_domains, checked_at))
    grant_check = check_claim_number(
        result.body, source.get("grant"), checked_at, "grant")
    checks.append(grant_check)

    if result.error is not None or result.status is None:
        status = "STALE"
    elif result.status == 429:
        status = "LIMITED"
    elif checks[0].outcome != "PASS":
        status = "DOWN"
    else:
        status = "LIVE"

    kept_status, js_note = _thin_content_note(
        checks, result, previous, ("LIVE", "LIMITED"))
    if kept_status is not None:
        status = kept_status

    cooldown_h = _cooldown_hours(source.get("cooldown_seconds"))
    cooldown_check = None
    if cooldown_h is not None and result.ok:
        cooldown_check = check_claim_number(
            result.body, cooldown_h, checked_at, "cooldown_jam")
        checks.append(cooldown_check)

    evidence = _evidence_from_checks(source["url"], checks, checked_at)
    if js_note:
        evidence["observed"] += "; " + js_note
    _carry_human_evidence(evidence, previous)
    flags = _requires_flags(source.get("requires"))
    scored = score_item("faucet", {
        "grant": source.get("grant"),
        "grant_published": source.get("grant") is not None,
        "claims_free": True,
        "actually_paid": False,
        "claims_grant": source.get("grant") is not None,
        "actually_gives": None,  # tidak bisa dibuktikan dari GET publik
        "live": status == "LIVE",
        "rate_limited": result.status == 429,
        "cooldown_honest": (
            True if cooldown_check and cooldown_check.outcome == "PASS"
            else False if cooldown_check and cooldown_check.outcome == "FAIL"
            else None
        ),
        "rules_published": bool(source.get("claim_path")),
        "checked_at": checked_at,
        "now": checked_at,
        **flags,
    }, config)
    scored = _preserve_verified_score(
        scored, previous, config, "faucet", source)

    item = {
        "id": source["id"],
        "name": source["name"],
        "chain": source.get("chain"),
        "url": source["url"],
        "grant": source.get("grant"),
        "grant_unit": source.get("grant_unit"),
        "cooldown_seconds": source.get("cooldown_seconds"),
        "daily_cap": source.get("daily_cap"),
        "claim_path": source.get("claim_path"),
        "requires": source.get("requires") or [],
        "status": status,
        "evidence": evidence,
        "score": {**scored.components, "total": scored.total},
        "verdict": scored.verdict,
    }
    return item, checks, scored


def _build_bounty_item(source, config, result, checked_at, previous):
    checks = []
    official_domains = source.get("official_domains") or config.get(
        "official_domains", []
    )
    checks.append(check_liveness(result, checked_at))
    checks.append(check_official_source(
        source["url"], official_domains, checked_at))
    fee = source.get("submit_fee")
    fee_check = check_claim_number(
        result.body, fee, checked_at, "submit_fee") if fee else None
    if fee_check is not None:
        checks.append(fee_check)

    if result.error is not None or result.status is None:
        status = "STALE"
    elif checks[0].outcome != "PASS":
        status = "STALE"
    else:
        status = source.get("status") or "OPEN"

    kept_status, js_note = _thin_content_note(
        checks, result, previous, ("OPEN",))
    if kept_status is not None:
        status = kept_status

    scope = source.get("scope") or ""
    scope_clarity = (
        "clear" if len(scope) >= 40 else "partial" if scope else None
    )
    max_reward = source.get("max_reward")
    currency = source.get("reward_currency")
    if max_reward and currency:
        payout_clarity = "clear"
    elif max_reward or currency:
        payout_clarity = "partial"
    else:
        payout_clarity = None

    evidence = _evidence_from_checks(source["url"], checks, checked_at)
    if js_note:
        evidence["observed"] += "; " + js_note
    _carry_human_evidence(evidence, previous)
    scored = score_item("bounty", {
        "submit_fee": fee,
        "claims_free": fee == 0,
        "actually_paid": False,  # hanya bisa True dari bukti manual
        "kyc_required": source.get("kyc_required"),
        "scope_clarity": scope_clarity,
        "payout_clarity": payout_clarity,
        "status": status,
        "deadline": source.get("deadline"),
        "checked_at": checked_at,
        "now": checked_at,
    }, config)
    scored = _preserve_verified_score(
        scored, previous, config, "bounty", source)

    item = {
        "id": source["id"],
        "name": source["name"],
        "platform": source.get("platform"),
        "url": source["url"],
        "submit_fee": fee,
        "fee_currency": source.get("fee_currency"),
        "kyc_required": source.get("kyc_required"),
        "scope": scope,
        "max_reward": max_reward,
        "reward_currency": currency,
        "deadline": source.get("deadline"),
        "status": status,
        "evidence": evidence,
        "score": {**scored.components, "total": scored.total},
        "verdict": scored.verdict,
    }
    return item, checks, scored


_BUILDERS = {"faucet": _build_faucet_item, "bounty": _build_bounty_item}


def refresh_domain(domain, root, fetch_fn=None, now=None):
    """Refresh satu domain. Kembalikan ringkasan {domain, updated, stale, ...}."""
    if domain not in DATA_FILES:
        raise ValueError("domain tidak dikenal: %s" % domain)
    fetch_fn = fetch_fn or fetch_page
    now = now or _now_iso()
    config = load_domain_config(os.path.join(root, "domains", domain + ".yaml"))
    dataset = _load_dataset(root, DATA_FILES[domain])
    previous = {item.get("id"): item for item in dataset["items"]}
    builder = _BUILDERS[domain]

    conn = store_db.connect(os.path.join(root, "data", "skeleton.db"))
    updated, stale = 0, 0
    new_items = []
    seen_ids = set()
    for source in config.get("sources", []):
        item_id = source["id"]
        seen_ids.add(item_id)
        old = previous.get(item_id)
        result = fetch_fn(source["url"])
        if result.error is not None or result.status is None:
            # Fetch gagal: STALE, checked_at + skor + bukti lama dipertahankan.
            if old is not None:
                old = dict(old)
                old["status"] = "STALE"
                new_items.append(old)
            else:
                new_items.append({
                    "id": item_id,
                    "name": source.get("name"),
                    "url": source["url"],
                    "status": "STALE",
                    "evidence": {
                        "url": source["url"],
                        "checked_at": None,
                        "observed": "belum pernah terverifikasi (fetch gagal: %s)"
                        % result.error,
                    },
                    "score": {"total": 0},
                    "verdict": "NEEDS HUMAN",
                })
            stale += 1
            continue
        item, checks, scored = builder(source, config, result, now, old)
        new_items.append(item)
        store_db.upsert_item(
            conn, item_id, domain, item.get("name") or item_id,
            item["url"], item["status"], item, now)
        for check in checks:
            store_db.record_verification(
                conn, item_id, check.name, check.outcome,
                check.evidence, check.checked_at)
        store_db.record_score(
            conn, item_id, scored.total, scored.components,
            scored.verdict, now)
        if item["status"] == "STALE":
            stale += 1
        updated += 1

    # Item lama yang tidak lagi ada di daftar sumber: dipertahankan apa adanya.
    for item_id, old in previous.items():
        if item_id not in seen_ids:
            new_items.append(old)

    dataset["items"] = new_items
    dataset["generated_at"] = now
    dataset["generator"] = GENERATOR
    changed = _write_if_changed(
        os.path.join(root, "data", DATA_FILES[domain]), dataset)
    conn.close()
    return {
        "domain": domain,
        "generated_at": now,
        "updated": updated,
        "stale": stale,
        "total": len(new_items),
        "changed": changed,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Refresh data watchdog-skeleton dari sumber live")
    parser.add_argument("--root", default=os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))))
    parser.add_argument("--domain", choices=["faucet", "bounty", "all"],
                        default="all")
    args = parser.parse_args(argv)
    domains = ["faucet", "bounty"] if args.domain == "all" else [args.domain]
    summaries = [refresh_domain(d, args.root) for d in domains]
    print(json.dumps(summaries, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
