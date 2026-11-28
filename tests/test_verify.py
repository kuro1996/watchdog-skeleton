"""Tes verify: liveness, klaim angka, sumber resmi."""

import os
import unittest

from skeleton.ingest.fetch import FetchResult
from skeleton.verify.checks import (
    check_claim_number,
    check_liveness,
    check_official_source,
    run_checks,
    worst_outcome,
)

FIXTURES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures")
NOW = "2026-11-28T22:00:00+07:00"


def _read(name):
    with open(os.path.join(FIXTURES, name), encoding="utf-8") as fh:
        return fh.read()


class TestLiveness(unittest.TestCase):
    def test_good_page_passes(self):
        result = FetchResult("https://example.org", 200, _read("faucet-page.html"))
        check = check_liveness(result, NOW)
        self.assertEqual(check.outcome, "PASS")
        self.assertIn("200", check.evidence)

    def test_non_200_fails(self):
        result = FetchResult("https://example.org", 503, "")
        check = check_liveness(result, NOW)
        self.assertEqual(check.outcome, "FAIL")
        self.assertIn("503", check.evidence)

    def test_fetch_error_is_stale(self):
        result = FetchResult("https://example.org", None, "", error="URLError: down")
        check = check_liveness(result, NOW)
        self.assertEqual(check.outcome, "STALE")
        self.assertIn("fetch gagal", check.evidence)

    def test_thin_page_fails(self):
        result = FetchResult("https://example.org", 200, _read("thin-page.html"))
        check = check_liveness(result, NOW)
        self.assertEqual(check.outcome, "FAIL")
        self.assertIn("tipis", check.evidence)

    def test_error_marker_page_fails(self):
        body = "<html><body>" + "x" * 200 + " Page Not Found</body></html>"
        result = FetchResult("https://example.org", 200, body)
        check = check_liveness(result, NOW)
        self.assertEqual(check.outcome, "FAIL")


class TestClaimNumber(unittest.TestCase):
    def test_grant_found(self):
        check = check_claim_number(_read("faucet-page.html"), "0.3", NOW, "grant")
        self.assertEqual(check.outcome, "PASS")

    def test_grant_missing(self):
        check = check_claim_number(_read("faucet-page.html"), "99", NOW, "grant")
        self.assertEqual(check.outcome, "FAIL")
        self.assertIn("TIDAK ditemukan", check.evidence)

    def test_claim_none_is_stale(self):
        check = check_claim_number(_read("faucet-page.html"), None, NOW, "grant")
        self.assertEqual(check.outcome, "STALE")

    def test_claim_numeric_input(self):
        check = check_claim_number("grant 0.5 ETH per claim", 0.5, NOW, "grant")
        self.assertEqual(check.outcome, "PASS")

    def test_claim_comma_decimal(self):
        check = check_claim_number("grant 0,3 tBNB", "0.3", NOW, "grant")
        self.assertEqual(check.outcome, "PASS")

    def test_claim_non_numeric_is_stale(self):
        check = check_claim_number("teks apa saja", "bukan-angka", NOW, "grant")
        self.assertEqual(check.outcome, "STALE")


class TestOfficialSource(unittest.TestCase):
    def test_exact_domain_passes(self):
        check = check_official_source(
            "https://testnet.bnbchain.org/faucet-smart", ["bnbchain.org"], NOW)
        self.assertEqual(check.outcome, "PASS")

    def test_subdomain_passes(self):
        check = check_official_source(
            "https://docs.bnbchain.org/x", ["bnbchain.org"], NOW)
        self.assertEqual(check.outcome, "PASS")

    def test_other_domain_fails(self):
        check = check_official_source(
            "https://evil-bnbchain.org/faucet", ["bnbchain.org"], NOW)
        self.assertEqual(check.outcome, "FAIL")

    def test_lookalike_suffix_fails(self):
        # bnbchain.org.evil.com bukan subdomain bnbchain.org.
        check = check_official_source(
            "https://bnbchain.org.evil.com/", ["bnbchain.org"], NOW)
        self.assertEqual(check.outcome, "FAIL")

    def test_empty_url_is_stale(self):
        check = check_official_source("", ["bnbchain.org"], NOW)
        self.assertEqual(check.outcome, "STALE")

    def test_empty_domain_list_fails(self):
        check = check_official_source("https://example.org/", [], NOW)
        self.assertEqual(check.outcome, "FAIL")


class TestRunChecks(unittest.TestCase):
    def test_all_pass(self):
        result = FetchResult("https://example.org", 200, _read("faucet-page.html"))
        checks = run_checks(
            "https://testnet.bnbchain.org/faucet-smart", result,
            {"grant": "0.3"}, ["bnbchain.org"], NOW)
        self.assertEqual([c.outcome for c in checks], ["PASS", "PASS", "PASS"])
        self.assertEqual(worst_outcome(checks), "PASS")

    def test_worst_outcome_priority(self):
        from skeleton.verify.checks import CheckResult
        self.assertEqual(worst_outcome([
            CheckResult("a", "PASS", "", NOW),
            CheckResult("b", "STALE", "", NOW),
        ]), "STALE")
        self.assertEqual(worst_outcome([
            CheckResult("a", "STALE", "", NOW),
            CheckResult("b", "FAIL", "", NOW),
        ]), "FAIL")

    def test_check_result_serializes(self):
        result = FetchResult("https://example.org", 200, _read("faucet-page.html"))
        checks = run_checks("https://example.org", result, {}, [], NOW)
        data = [c.to_dict() for c in checks]
        self.assertEqual(data[0]["name"], "liveness")
        self.assertEqual(data[0]["checked_at"], NOW)


if __name__ == "__main__":
    unittest.main()
