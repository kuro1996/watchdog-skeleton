"""Tes ingest: fetch halaman publik, JSON API, RSS/Atom (fixture lokal)."""

import io
import json
import os
import unittest
import urllib.error

from skeleton.ingest.fetch import FetchResult, fetch_json, fetch_page
from skeleton.ingest.json_api import fetch_api_list
from skeleton.ingest.rss import parse_feed

FIXTURES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures")


class _FakeHeaders:
    def __init__(self, charset="utf-8"):
        self._charset = charset

    def get_content_charset(self):
        return self._charset


class _FakeResponse:
    def __init__(self, body, status=200, url="https://example.org/x"):
        if isinstance(body, str):
            body = body.encode("utf-8")
        self._body = body
        self.status = status
        self.url = url
        self.headers = _FakeHeaders()

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


def _read_fixture(name):
    with open(os.path.join(FIXTURES, name), encoding="utf-8") as fh:
        return fh.read()


class TestFetchPage(unittest.TestCase):
    def test_success_returns_body(self):
        opener = lambda req, timeout=None: _FakeResponse("<html>ok</html>")
        result = fetch_page("https://example.org/x", opener=opener)
        self.assertTrue(result.ok)
        self.assertEqual(result.status, 200)
        self.assertEqual(result.body, "<html>ok</html>")
        self.assertEqual(result.attempts, 1)

    def test_http_error_404_no_retry(self):
        def opener(req, timeout=None):
            raise urllib.error.HTTPError(req.full_url, 404, "Not Found", {}, io.BytesIO(b""))
        result = fetch_page("https://example.org/x", opener=opener)
        self.assertFalse(result.ok)
        self.assertEqual(result.status, 404)
        self.assertEqual(result.attempts, 1)
        self.assertIn("404", result.error)

    def test_transient_error_retries_once(self):
        calls = {"n": 0}

        def opener(req, timeout=None):
            calls["n"] += 1
            if calls["n"] == 1:
                raise urllib.error.URLError("temporary failure")
            return _FakeResponse("pulih")

        result = fetch_page("https://example.org/x", opener=opener)
        self.assertTrue(result.ok)
        self.assertEqual(calls["n"], 2)
        self.assertEqual(result.attempts, 2)

    def test_persistent_error_after_retry(self):
        def opener(req, timeout=None):
            raise urllib.error.URLError("down")
        result = fetch_page("https://example.org/x", opener=opener)
        self.assertFalse(result.ok)
        self.assertIsNone(result.status)
        self.assertEqual(result.attempts, 2)
        self.assertIn("URLError", result.error)

    def test_timeout_counts_as_failure(self):
        def opener(req, timeout=None):
            raise TimeoutError("timed out")
        result = fetch_page("https://example.org/x", timeout=5, opener=opener)
        self.assertFalse(result.ok)
        self.assertIn("TimeoutError", result.error)

    def test_user_agent_sent(self):
        seen = {}

        def opener(req, timeout=None):
            seen["ua"] = req.get_header("User-agent")
            return _FakeResponse("ok")

        fetch_page("https://example.org/x", opener=opener)
        self.assertIn("WatchdogSkeleton", seen["ua"])

    def test_fetch_json_valid(self):
        payload = {"items": [{"id": "a"}]}
        opener = lambda req, timeout=None: _FakeResponse(json.dumps(payload))
        data, result = fetch_json("https://example.org/api", opener=opener)
        self.assertEqual(data, payload)
        self.assertTrue(result.ok)

    def test_fetch_json_invalid(self):
        opener = lambda req, timeout=None: _FakeResponse("bukan json {")
        data, result = fetch_json("https://example.org/api", opener=opener)
        self.assertIsNone(data)
        self.assertIn("invalid JSON", result.error)


class TestJsonApi(unittest.TestCase):
    def test_list_payload(self):
        opener = lambda req, timeout=None: _FakeResponse('[{"id": "a"}]')
        items, result = fetch_api_list("https://example.org/api", opener=opener)
        self.assertEqual(items, [{"id": "a"}])

    def test_dict_with_items_key(self):
        opener = lambda req, timeout=None: _FakeResponse('{"items": [{"id": "b"}]}')
        items, result = fetch_api_list("https://example.org/api", opener=opener)
        self.assertEqual(items, [{"id": "b"}])

    def test_unrecognized_shape(self):
        opener = lambda req, timeout=None: _FakeResponse('{"foo": 1}')
        items, result = fetch_api_list("https://example.org/api", opener=opener)
        self.assertIsNone(items)
        self.assertIn("tidak dikenali", result.error)

    def test_fetch_failure_propagates(self):
        def opener(req, timeout=None):
            raise urllib.error.URLError("down")
        items, result = fetch_api_list("https://example.org/api", opener=opener)
        self.assertIsNone(items)
        self.assertFalse(result.ok)


class TestRss(unittest.TestCase):
    def test_rss_two_items(self):
        items = parse_feed(_read_fixture("feed.xml"))
        self.assertEqual(len(items), 2)
        self.assertEqual(items[0]["title"], "Faucet A kembali online")
        self.assertEqual(items[0]["link"], "https://example.org/faucet-a")
        self.assertIn("28 Nov 2026", items[0]["published"])
        self.assertIn("maintenance", items[0]["summary"])

    def test_atom_one_entry(self):
        items = parse_feed(_read_fixture("feed-atom.xml"))
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["title"], "Update faucet C")
        self.assertEqual(items[0]["link"], "https://example.org/faucet-c")
        self.assertIn("0.5 tBNB", items[0]["summary"])

    def test_broken_xml_raises(self):
        with self.assertRaises(ValueError):
            parse_feed("<rss><channel><unclosed>")

    def test_unknown_root_raises(self):
        with self.assertRaises(ValueError):
            parse_feed("<html><body>hi</body></html>")

    def test_fetch_result_ok_property(self):
        self.assertTrue(FetchResult("https://x", 200, "b").ok)
        self.assertFalse(FetchResult("https://x", 404, "").ok)
        self.assertFalse(FetchResult("https://x", None, "", error="boom").ok)


if __name__ == "__main__":
    unittest.main()
