"""Tes mesin rubrik (SPEC §4.3): bobot, pita verdict, hard-fail, NEEDS HUMAN."""

import copy
import os
import unittest

from skeleton.score.config import load_domain_config
from skeleton.score.rubric import score_item

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOW = "2026-11-28T22:00:00+07:00"

FAUCET_CONFIG = load_domain_config(os.path.join(ROOT, "domains", "faucet.yaml"))
BOUNTY_CONFIG = load_domain_config(os.path.join(ROOT, "domains", "bounty.yaml"))

FAUCET_PERFECT = {
    "grant": "0.3", "grant_published": True,
    "claims_free": True, "actually_paid": False,
    "claims_grant": True, "actually_gives": True,
    "live": True, "rate_limited": False, "cooldown_honest": True,
    "rules_published": True,
    "checked_at": NOW, "now": NOW,
    "requires_paywall": False, "requires_kyc": False,
    "requires_payment": False, "requires_wallet_connect": False,
}

BOUNTY_PERFECT = {
    "submit_fee": 0, "claims_free": True, "actually_paid": False,
    "kyc_required": False, "scope_clarity": "clear",
    "payout_clarity": "clear", "status": "OPEN",
    "deadline": "2027-06-01T00:00:00+07:00",
    "checked_at": NOW, "now": NOW,
}


class TestFaucetRubric(unittest.TestCase):
    def test_perfect_scores_100_ok(self):
        result = score_item("faucet", FAUCET_PERFECT, FAUCET_CONFIG)
        self.assertEqual(result.total, 100)
        self.assertEqual(result.verdict, "OK")
        self.assertEqual(result.components, {
            "grant": 25, "access": 20, "reliability": 25,
            "transparency": 15, "freshness": 15,
        })
        self.assertEqual(result.missing, [])
        self.assertIsNone(result.hard_fail)

    def test_wallet_connect_only_access_half(self):
        evidence = copy.deepcopy(FAUCET_PERFECT)
        evidence["requires_wallet_connect"] = True
        result = score_item("faucet", evidence, FAUCET_CONFIG)
        self.assertEqual(result.components["access"], 10)
        self.assertEqual(result.total, 90)
        self.assertEqual(result.verdict, "OK")

    def test_paywall_access_zero(self):
        evidence = copy.deepcopy(FAUCET_PERFECT)
        evidence["requires_paywall"] = True
        result = score_item("faucet", evidence, FAUCET_CONFIG)
        self.assertEqual(result.components["access"], 0)

    def test_rate_limited_reliability_half(self):
        evidence = copy.deepcopy(FAUCET_PERFECT)
        evidence["rate_limited"] = True
        result = score_item("faucet", evidence, FAUCET_CONFIG)
        self.assertEqual(result.components["reliability"], 10)

    def test_down_reliability_zero(self):
        evidence = copy.deepcopy(FAUCET_PERFECT)
        evidence["live"] = False
        result = score_item("faucet", evidence, FAUCET_CONFIG)
        self.assertEqual(result.components["reliability"], 0)

    def test_freshness_decays(self):
        evidence = copy.deepcopy(FAUCET_PERFECT)
        evidence["checked_at"] = "2026-11-27T16:00:00+07:00"  # 30 jam lalu
        result = score_item("faucet", evidence, FAUCET_CONFIG)
        self.assertEqual(result.components["freshness"], 8)
        evidence["checked_at"] = "2026-11-24T22:00:00+07:00"  # 4 hari lalu
        result = score_item("faucet", evidence, FAUCET_CONFIG)
        self.assertEqual(result.components["freshness"], 0)

    def test_transparency_partial(self):
        evidence = copy.deepcopy(FAUCET_PERFECT)
        evidence["rules_published"] = "partial"
        result = score_item("faucet", evidence, FAUCET_CONFIG)
        self.assertEqual(result.components["transparency"], 7)

    def test_caution_band(self):
        # grant 25 + access 20 + freshness 15 = 60, sisanya 0.
        evidence = copy.deepcopy(FAUCET_PERFECT)
        evidence["live"] = False
        evidence["rules_published"] = False
        result = score_item("faucet", evidence, FAUCET_CONFIG)
        self.assertEqual(result.total, 60)
        self.assertEqual(result.verdict, "CAUTION")

    def test_avoid_band(self):
        evidence = copy.deepcopy(FAUCET_PERFECT)
        evidence["grant"] = "0"
        evidence["requires_paywall"] = True
        evidence["live"] = False
        evidence["rules_published"] = False
        evidence["checked_at"] = "2026-11-20T22:00:00+07:00"
        result = score_item("faucet", evidence, FAUCET_CONFIG)
        self.assertEqual(result.total, 0)
        self.assertEqual(result.verdict, "AVOID")

    def test_missing_grant_needs_human(self):
        evidence = copy.deepcopy(FAUCET_PERFECT)
        del evidence["grant"]
        evidence["grant_published"] = None
        result = score_item("faucet", evidence, FAUCET_CONFIG)
        self.assertEqual(result.verdict, "NEEDS HUMAN")
        self.assertIn("grant", result.missing)

    def test_hard_fail_claims_free_but_paid(self):
        evidence = copy.deepcopy(FAUCET_PERFECT)
        evidence["actually_paid"] = True
        result = score_item("faucet", evidence, FAUCET_CONFIG)
        self.assertEqual(result.total, 100)
        self.assertEqual(result.verdict, "AVOID")
        self.assertIsNotNone(result.hard_fail)

    def test_hard_fail_claims_grant_but_gives_nothing(self):
        evidence = copy.deepcopy(FAUCET_PERFECT)
        evidence["actually_gives"] = False
        result = score_item("faucet", evidence, FAUCET_CONFIG)
        self.assertEqual(result.verdict, "AVOID")
        self.assertIn("gives nothing", result.hard_fail)

    def test_unknown_domain_rejected(self):
        with self.assertRaises(ValueError):
            score_item("tidak-ada", FAUCET_PERFECT, FAUCET_CONFIG)

    def test_config_weights_drive_scores(self):
        config = copy.deepcopy(FAUCET_CONFIG)
        config["rubric"]["weights"] = {
            "grant": 50, "access": 10, "reliability": 20,
            "transparency": 10, "freshness": 10,
        }
        result = score_item("faucet", FAUCET_PERFECT, config)
        self.assertEqual(result.components["grant"], 50)
        self.assertEqual(result.components["access"], 10)
        self.assertEqual(result.total, 100)

    def test_bad_weight_total_rejected(self):
        config = copy.deepcopy(FAUCET_CONFIG)
        config["rubric"]["weights"]["grant"] = 99
        with self.assertRaises(ValueError):
            score_item("faucet", FAUCET_PERFECT, config)


class TestBountyRubric(unittest.TestCase):
    def test_perfect_scores_100_ok(self):
        result = score_item("bounty", BOUNTY_PERFECT, BOUNTY_CONFIG)
        self.assertEqual(result.total, 100)
        self.assertEqual(result.verdict, "OK")
        self.assertEqual(result.components, {
            "free_to_submit": 30, "no_kyc": 20, "scope": 20,
            "payout": 15, "liveness": 15,
        })

    def test_paid_submit_fee_zero_and_capped(self):
        # SPEC §4.2: berbayar -> free_to_submit 0 dan verdict maks CAUTION.
        evidence = copy.deepcopy(BOUNTY_PERFECT)
        evidence["submit_fee"] = 50
        result = score_item("bounty", evidence, BOUNTY_CONFIG)
        self.assertEqual(result.components["free_to_submit"], 0)
        self.assertEqual(result.total, 70)
        self.assertEqual(result.verdict, "CAUTION")

    def test_kyc_required_loses_no_kyc_points(self):
        evidence = copy.deepcopy(BOUNTY_PERFECT)
        evidence["kyc_required"] = True
        result = score_item("bounty", evidence, BOUNTY_CONFIG)
        self.assertEqual(result.components["no_kyc"], 0)
        self.assertEqual(result.total, 80)

    def test_kyc_unknown_needs_human(self):
        evidence = copy.deepcopy(BOUNTY_PERFECT)
        evidence["kyc_required"] = None
        result = score_item("bounty", evidence, BOUNTY_CONFIG)
        self.assertEqual(result.verdict, "NEEDS HUMAN")
        self.assertIn("no_kyc", result.missing)

    def test_scope_partial(self):
        evidence = copy.deepcopy(BOUNTY_PERFECT)
        evidence["scope_clarity"] = "partial"
        result = score_item("bounty", evidence, BOUNTY_CONFIG)
        self.assertEqual(result.components["scope"], 10)

    def test_payout_partial(self):
        evidence = copy.deepcopy(BOUNTY_PERFECT)
        evidence["payout_clarity"] = "partial"
        result = score_item("bounty", evidence, BOUNTY_CONFIG)
        self.assertEqual(result.components["payout"], 7)

    def test_closed_program_liveness_zero(self):
        evidence = copy.deepcopy(BOUNTY_PERFECT)
        evidence["status"] = "CLOSED"
        result = score_item("bounty", evidence, BOUNTY_CONFIG)
        self.assertEqual(result.components["liveness"], 0)

    def test_deadline_passed_liveness_zero(self):
        evidence = copy.deepcopy(BOUNTY_PERFECT)
        evidence["deadline"] = "2026-11-01T00:00:00+07:00"
        result = score_item("bounty", evidence, BOUNTY_CONFIG)
        self.assertEqual(result.components["liveness"], 0)

    def test_no_deadline_liveness_partial(self):
        evidence = copy.deepcopy(BOUNTY_PERFECT)
        evidence["deadline"] = None
        result = score_item("bounty", evidence, BOUNTY_CONFIG)
        self.assertEqual(result.components["liveness"], 7)
        self.assertEqual(result.total, 92)

    def test_hard_fail_paid_despite_free_claim(self):
        evidence = copy.deepcopy(BOUNTY_PERFECT)
        evidence["actually_paid"] = True
        result = score_item("bounty", evidence, BOUNTY_CONFIG)
        self.assertEqual(result.verdict, "AVOID")

    def test_avoid_band(self):
        evidence = copy.deepcopy(BOUNTY_PERFECT)
        evidence["submit_fee"] = 75
        evidence["kyc_required"] = True
        evidence["scope_clarity"] = "none"
        evidence["payout_clarity"] = "none"
        evidence["status"] = "CLOSED"
        result = score_item("bounty", evidence, BOUNTY_CONFIG)
        self.assertEqual(result.total, 0)
        self.assertEqual(result.verdict, "AVOID")

    def test_to_dict_roundtrip(self):
        result = score_item("bounty", BOUNTY_PERFECT, BOUNTY_CONFIG)
        data = result.to_dict()
        self.assertEqual(data["total"], 100)
        self.assertEqual(data["verdict"], "OK")


if __name__ == "__main__":
    unittest.main()
