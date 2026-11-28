"""Tes refresh.py dengan fetch palsu (tanpa jaringan live)."""

import json
import os
import tempfile
import unittest

from skeleton.ingest.fetch import FetchResult
from skeleton.refresh import _write_if_changed, refresh_domain

NOW = "2026-11-28T22:00:00+07:00"
PAGE = (
    "<html><body><h1>BNB Chain Testnet Faucet</h1>"
    "<p>Claim test tBNB. Each user can receive up to 0.3 tBNB per day. "
    "Cooldown: 24 hours between claims. Rules: enter your testnet address "
    "and click Give me BNB. This faucet is free, no payment required.</p>"
    "</body></html>"
)

FAUCET_YAML = """domain: faucet
version: 1
official_domains:
  - bnbchain.org
rubric:
  weights:
    grant: 25
    access: 20
    reliability: 25
    transparency: 15
    freshness: 15
  verdict_bands:
    ok_min: 70
    caution_min: 40
  required_fields:
    - grant
    - url
    - chain
sources:
  - id: bnb-testnet-faucet
    name: BNB Chain Testnet Faucet
    chain: BNB Smart Chain Testnet
    url: https://testnet.bnbchain.org/faucet-smart
    grant: "0.3"
    grant_unit: tBNB
    cooldown_seconds: 86400
    daily_cap: null
    claim_path: masukkan alamat testnet lalu klaim
    requires:
      - alamat testnet
    official_domains:
      - bnbchain.org
"""


def _ok_fetch(url):
    return FetchResult(url, 200, PAGE, final_url=url)


def _fail_fetch(url):
    return FetchResult(url, None, "", error="URLError: down")


class TestRefresh(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        os.makedirs(os.path.join(self.root, "domains"))
        os.makedirs(os.path.join(self.root, "data"))
        with open(os.path.join(self.root, "domains", "faucet.yaml"), "w") as fh:
            fh.write(FAUCET_YAML)
        with open(os.path.join(self.root, "data", "faucets.json"), "w") as fh:
            json.dump({"generated_at": None, "generator": "skeleton/refresh.py",
                       "items": []}, fh)

    def tearDown(self):
        self.tmp.cleanup()

    def _load(self):
        with open(os.path.join(self.root, "data", "faucets.json")) as fh:
            return json.load(fh)

    def test_refresh_creates_live_item(self):
        summary = refresh_domain("faucet", self.root, fetch_fn=_ok_fetch,
                                 now=NOW)
        self.assertEqual(summary["updated"], 1)
        self.assertEqual(summary["stale"], 0)
        self.assertTrue(summary["changed"])
        data = self._load()
        self.assertEqual(len(data["items"]), 1)
        item = data["items"][0]
        self.assertEqual(item["id"], "bnb-testnet-faucet")
        self.assertEqual(item["status"], "LIVE")
        self.assertEqual(item["grant"], "0.3")
        self.assertEqual(item["evidence"]["checked_at"], NOW)
        self.assertEqual(item["score"]["total"], 100)
        self.assertEqual(item["verdict"], "OK")

    def test_refresh_no_change_second_run(self):
        refresh_domain("faucet", self.root, fetch_fn=_ok_fetch, now=NOW)
        summary = refresh_domain("faucet", self.root, fetch_fn=_ok_fetch,
                                 now=NOW)
        self.assertFalse(summary["changed"])

    def test_fetch_failure_goes_stale_keeps_checked_at(self):
        refresh_domain("faucet", self.root, fetch_fn=_ok_fetch, now=NOW)
        summary = refresh_domain("faucet", self.root, fetch_fn=_fail_fetch,
                                 now="2026-11-29T00:00:00+07:00")
        self.assertEqual(summary["stale"], 1)
        item = self._load()["items"][0]
        self.assertEqual(item["status"], "STALE")
        # checked_at TERAKHIR dipertahankan, bukan waktu refresh yang gagal.
        self.assertEqual(item["evidence"]["checked_at"], NOW)
        self.assertEqual(item["verdict"], "OK")  # skor lama dipertahankan

    def test_first_run_failure_creates_needs_human(self):
        summary = refresh_domain("faucet", self.root, fetch_fn=_fail_fetch,
                                 now=NOW)
        self.assertEqual(summary["stale"], 1)
        item = self._load()["items"][0]
        self.assertEqual(item["status"], "STALE")
        self.assertEqual(item["verdict"], "NEEDS HUMAN")
        self.assertIsNone(item["evidence"]["checked_at"])

    def test_unknown_domain_rejected(self):
        with self.assertRaises(ValueError):
            refresh_domain("tidak-ada", self.root, fetch_fn=_ok_fetch, now=NOW)

    def test_write_if_changed(self):
        path = os.path.join(self.root, "data", "x.json")
        self.assertTrue(_write_if_changed(path, {"a": 1}))
        self.assertFalse(_write_if_changed(path, {"a": 1}))
        self.assertTrue(_write_if_changed(path, {"a": 2}))

    def test_refresh_preserves_verified_scores(self):
        """Skor terverifikasi peneliti dipertahankan; hanya freshness yang
        diperbarui (baru dicek = 15) dan total/verdict dihitung ulang."""
        seed = {
            "generated_at": "2026-11-28T20:00:00+07:00",
            "generator": "skeleton/refresh.py",
            "items": [{
                "id": "bnb-testnet-faucet",
                "name": "BNB Chain Testnet Faucet",
                "chain": "BNB Smart Chain Testnet",
                "url": "https://testnet.bnbchain.org/faucet-smart",
                "grant": "0.3",
                "grant_unit": "tBNB",
                "cooldown_seconds": 86400,
                "daily_cap": None,
                "claim_path": "masukkan alamat testnet lalu klaim",
                "requires": ["alamat testnet"],
                "status": "LIVE",
                "evidence": {
                    "url": "https://testnet.bnbchain.org/faucet-smart",
                    "checked_at": "2026-11-28T20:00:00+07:00",
                    "observed": "verifikasi manual peneliti",
                },
                "score": {"grant": 20, "access": 16, "reliability": 23,
                          "transparency": 13, "freshness": 8, "total": 80},
                "verdict": "OK",
            }],
        }
        with open(os.path.join(self.root, "data", "faucets.json"), "w") as fh:
            json.dump(seed, fh)
        refresh_domain("faucet", self.root, fetch_fn=_ok_fetch, now=NOW)
        item = self._load()["items"][0]
        self.assertEqual(item["score"]["grant"], 20)
        self.assertEqual(item["score"]["access"], 16)
        self.assertEqual(item["score"]["reliability"], 23)
        self.assertEqual(item["score"]["transparency"], 13)
        self.assertEqual(item["score"]["freshness"], 15)
        self.assertEqual(item["score"]["total"], 87)
        self.assertEqual(item["verdict"], "OK")
        self.assertEqual(item["evidence"]["checked_at"], NOW)
        self.assertEqual(
            item["evidence"]["human_observed"], "verifikasi manual peneliti")

    def test_refresh_thin_content_keeps_previous_status(self):
        """Halaman HTTP 200 tapi konten terlalu tipis (JS-gated) tidak boleh
        dinyatakan DOWN — status terakhir yang terverifikasi dipertahankan."""
        yaml_text = """domain: faucet
version: 1
official_domains:
  - cloud.google.com
rubric:
  weights:
    grant: 25
    access: 20
    reliability: 25
    transparency: 15
    freshness: 15
  verdict_bands:
    ok_min: 70
    caution_min: 40
  required_fields:
    - grant
    - url
    - chain
sources:
  - id: google-cloud-sepolia
    name: Google Cloud Web3 Faucet (Sepolia)
    chain: Ethereum Sepolia
    url: https://cloud.google.com/application/web3/faucet/ethereum/sepolia
    grant: "0.05"
    grant_unit: ETH
    cooldown_seconds: null
    daily_cap: null
    claim_path: login akun Google lalu klaim
    requires:
      - akun Google
    official_domains:
      - cloud.google.com
"""
        with open(os.path.join(self.root, "domains", "faucet.yaml"), "w") as fh:
            fh.write(yaml_text)
        seed = {
            "generated_at": "2026-11-28T20:00:00+07:00",
            "generator": "skeleton/refresh.py",
            "items": [{
                "id": "google-cloud-sepolia",
                "name": "Google Cloud Web3 Faucet (Sepolia)",
                "chain": "Ethereum Sepolia",
                "url": "https://cloud.google.com/application/web3/faucet/ethereum/sepolia",
                "grant": "0.05",
                "grant_unit": "ETH",
                "cooldown_seconds": None,
                "daily_cap": None,
                "claim_path": "login akun Google lalu klaim",
                "requires": ["akun Google"],
                "status": "LIVE",
                "evidence": {
                    "url": "https://cloud.google.com/application/web3/faucet/ethereum/sepolia",
                    "checked_at": "2026-11-28T20:00:00+07:00",
                    "observed": "verifikasi browser peneliti",
                },
                "score": {"grant": 14, "access": 15, "reliability": 20,
                          "transparency": 10, "freshness": 15, "total": 74},
                "verdict": "OK",
            }],
        }
        with open(os.path.join(self.root, "data", "faucets.json"), "w") as fh:
            json.dump(seed, fh)

        def _thin_fetch(url):
            return FetchResult(
                url, 200, "<html><head></head><body><div id='root'>"
                "</div></body></html>", final_url=url)

        refresh_domain("faucet", self.root, fetch_fn=_thin_fetch, now=NOW)
        item = self._load()["items"][0]
        self.assertEqual(item["status"], "LIVE")
        self.assertEqual(item["score"]["total"], 74)
        self.assertEqual(item["verdict"], "OK")
        self.assertIn("JS-gated", item["evidence"]["observed"])

    def test_refresh_fee_change_uses_engine_scores(self):
        """Bila fakta material berubah (fee muncul), skor lama TIDAK
        dipertahankan — skor mesin yang berlaku."""
        yaml_text = """domain: bounty
version: 1
official_domains:
  - immunefi.com
rubric:
  weights:
    free_to_submit: 30
    no_kyc: 20
    scope: 20
    payout: 15
    liveness: 15
  verdict_bands:
    ok_min: 70
    caution_min: 40
  required_fields:
    - submit_fee
    - kyc_required
    - scope
    - max_reward
    - url
sources:
  - id: immunefi-sp1
    name: Immunefi — SP1
    platform: Immunefi
    url: https://immunefi.com/bug-bounty/sp1/information/
    submit_fee: 25
    fee_currency: USDC
    kyc_required: false
    scope: SP1 zero-knowledge virtual machine berbasis RISC-V untuk membuktikan eksekusi program Rust.
    max_reward: "15000"
    reward_currency: USD
    deadline: null
    official_domains:
      - immunefi.com
"""
        with open(os.path.join(self.root, "domains", "bounty.yaml"), "w") as fh:
            fh.write(yaml_text)
        seed = {
            "generated_at": "2026-11-28T20:00:00+07:00",
            "generator": "skeleton/refresh.py",
            "items": [{
                "id": "immunefi-sp1",
                "name": "Immunefi — SP1",
                "platform": "Immunefi",
                "url": "https://immunefi.com/bug-bounty/sp1/information/",
                "submit_fee": 0,
                "fee_currency": "USDC",
                "kyc_required": False,
                "scope": "SP1 zero-knowledge virtual machine.",
                "max_reward": "15000",
                "reward_currency": "USD",
                "deadline": None,
                "status": "OPEN",
                "evidence": {
                    "url": "https://immunefi.com/bug-bounty/sp1/information/",
                    "checked_at": "2026-11-28T20:00:00+07:00",
                    "observed": "dulu gratis",
                },
                "score": {"free_to_submit": 30, "no_kyc": 20, "scope": 20,
                          "payout": 15, "liveness": 7, "total": 92},
                "verdict": "OK",
            }],
        }
        with open(os.path.join(self.root, "data", "bounties.json"), "w") as fh:
            json.dump(seed, fh)
        refresh_domain("bounty", self.root, fetch_fn=_ok_fetch, now=NOW)
        with open(os.path.join(self.root, "data", "bounties.json")) as fh:
            item = json.load(fh)["items"][0]
        self.assertEqual(item["submit_fee"], 25)
        self.assertEqual(item["score"]["free_to_submit"], 0)
        self.assertEqual(item["score"]["total"], 62)
        self.assertEqual(item["verdict"], "CAUTION")

    def test_refresh_writes_store_records(self):
        from skeleton.store import db
        refresh_domain("faucet", self.root, fetch_fn=_ok_fetch, now=NOW)
        conn = db.connect(os.path.join(self.root, "data", "skeleton.db"))
        try:
            detail = db.item_detail(conn, "bnb-testnet-faucet")
            self.assertIsNotNone(detail)
            self.assertEqual(detail["score"]["verdict"], "OK")
            self.assertGreaterEqual(len(detail["verifications"]), 3)
        finally:
            conn.close()


if __name__ == "__main__":
    unittest.main()
