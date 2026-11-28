"""Tes API read-only: semua GET + 405 untuk metode tulis + 404."""

import json
import os
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

from skeleton.api.server import load_dataset, make_handler

FAUCETS = {
    "generated_at": "2026-11-28T22:00:00+07:00",
    "generator": "skeleton/refresh.py",
    "items": [
        {
            "id": "bnb-testnet-faucet",
            "name": "BNB Chain Testnet Faucet",
            "status": "LIVE",
            "verdict": "OK",
            "score": {"grant": 25, "total": 90},
        },
        {
            "id": "quicknode-sepolia-faucet",
            "name": "QuickNode Sepolia",
            "status": "STALE",
            "verdict": "NEEDS HUMAN",
            "score": {"grant": 0, "total": 40},
        },
    ],
}
BOUNTIES = {
    "generated_at": "2026-11-28T22:00:00+07:00",
    "generator": "skeleton/refresh.py",
    "items": [
        {
            "id": "immunefi-sp1",
            "name": "Immunefi — SP1",
            "status": "OPEN",
            "verdict": "OK",
            "score": {"free_to_submit": 30, "total": 92},
        }
    ],
}


class TestApi(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        os.makedirs(os.path.join(self.tmp.name, "data"))
        with open(os.path.join(self.tmp.name, "data", "faucets.json"), "w") as fh:
            json.dump(FAUCETS, fh)
        with open(os.path.join(self.tmp.name, "data", "bounties.json"), "w") as fh:
            json.dump(BOUNTIES, fh)
        self.server = ThreadingHTTPServer(
            ("127.0.0.1", 0), make_handler(self.tmp.name))
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever,
                                       daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.tmp.cleanup()

    def _request(self, method, path):
        req = urllib.request.Request(
            "http://127.0.0.1:%d%s" % (self.port, path), method=method)
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                return resp.status, json.loads(resp.read())
        except urllib.error.HTTPError as err:
            return err.code, json.loads(err.read())

    def test_health(self):
        status, body = self._request("GET", "/health")
        self.assertEqual(status, 200)
        self.assertEqual(body["status"], "ok")
        self.assertTrue(body["report_only"])

    def test_index_lists_endpoints(self):
        status, body = self._request("GET", "/")
        self.assertEqual(status, 200)
        self.assertIn("/faucets", body["endpoints"])

    def test_list_faucets(self):
        status, body = self._request("GET", "/faucets")
        self.assertEqual(status, 200)
        self.assertEqual(len(body["items"]), 2)
        self.assertEqual(body["items"][0]["id"], "bnb-testnet-faucet")

    def test_get_faucet_by_id(self):
        status, body = self._request("GET", "/faucets/bnb-testnet-faucet")
        self.assertEqual(status, 200)
        self.assertEqual(body["verdict"], "OK")

    def test_get_faucet_missing_404(self):
        status, body = self._request("GET", "/faucets/tidak-ada")
        self.assertEqual(status, 404)

    def test_list_bounties(self):
        status, body = self._request("GET", "/bounties")
        self.assertEqual(status, 200)
        self.assertEqual(len(body["items"]), 1)

    def test_get_bounty_by_id(self):
        status, body = self._request("GET", "/bounties/immunefi-sp1")
        self.assertEqual(status, 200)
        self.assertEqual(body["status"], "OPEN")

    def test_get_bounty_missing_404(self):
        status, body = self._request("GET", "/bounties/tidak-ada")
        self.assertEqual(status, 404)

    def test_scores_view(self):
        status, body = self._request("GET", "/scores")
        self.assertEqual(status, 200)
        self.assertEqual(body["faucets"][0]["score"]["total"], 90)
        self.assertEqual(body["bounties"][0]["verdict"], "OK")

    def test_unknown_path_404(self):
        status, _ = self._request("GET", "/tidak-ada")
        self.assertEqual(status, 404)

    def test_post_405(self):
        status, body = self._request("POST", "/faucets")
        self.assertEqual(status, 405)
        self.assertIn("read-only", body["detail"])

    def test_put_405(self):
        status, _ = self._request("PUT", "/faucets/bnb-testnet-faucet")
        self.assertEqual(status, 405)

    def test_delete_405(self):
        status, _ = self._request("DELETE", "/bounties/immunefi-sp1")
        self.assertEqual(status, 405)

    def test_patch_405(self):
        status, _ = self._request("PATCH", "/health")
        self.assertEqual(status, 405)

    def test_load_dataset_missing_file(self):
        data = load_dataset("/tmp/tidak-ada-dir-ini", "faucets.json")
        self.assertEqual(data, {"generated_at": None, "items": []})


if __name__ == "__main__":
    unittest.main()
