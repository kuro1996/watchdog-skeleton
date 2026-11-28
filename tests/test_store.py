"""Tes store SQLite: items, verifications, scores."""

import os
import tempfile
import unittest

from skeleton.store import db

NOW = "2026-11-28T22:00:00+07:00"


class TestStore(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "test.db")
        self.conn = db.connect(self.path)

    def tearDown(self):
        self.conn.close()
        self.tmp.cleanup()

    def test_init_creates_tables(self):
        tables = {
            r[0] for r in self.conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }
        self.assertTrue({"items", "verifications", "scores"} <= tables)

    def test_upsert_and_get_item(self):
        db.upsert_item(self.conn, "f1", "faucet", "Faucet Satu",
                       "https://example.org", "LIVE", {"a": 1}, NOW)
        item = db.get_item(self.conn, "f1")
        self.assertEqual(item["name"], "Faucet Satu")
        self.assertEqual(item["status"], "LIVE")
        self.assertEqual(item["raw_json"], '{"a": 1}')

    def test_upsert_updates_existing(self):
        db.upsert_item(self.conn, "f1", "faucet", "Satu",
                       "https://example.org", "LIVE", {}, NOW)
        db.upsert_item(self.conn, "f1", "faucet", "Satu Baru",
                       "https://example.org", "DOWN", {}, NOW)
        self.assertEqual(db.get_item(self.conn, "f1")["name"], "Satu Baru")
        self.assertEqual(db.get_item(self.conn, "f1")["status"], "DOWN")
        self.assertEqual(len(db.list_items(self.conn)), 1)

    def test_get_missing_item_none(self):
        self.assertIsNone(db.get_item(self.conn, "tidak-ada"))

    def test_list_items_by_domain(self):
        db.upsert_item(self.conn, "f1", "faucet", "F1",
                       "https://a.example", "LIVE", {}, NOW)
        db.upsert_item(self.conn, "b1", "bounty", "B1",
                       "https://b.example", "OPEN", {}, NOW)
        self.assertEqual(len(db.list_items(self.conn)), 2)
        self.assertEqual(len(db.list_items(self.conn, "faucet")), 1)
        self.assertEqual(db.list_items(self.conn, "faucet")[0]["id"], "f1")

    def test_record_and_latest_verification(self):
        db.upsert_item(self.conn, "f1", "faucet", "F1",
                       "https://a.example", "LIVE", {}, NOW)
        db.record_verification(self.conn, "f1", "liveness", "PASS", "ok", NOW)
        db.record_verification(self.conn, "f1", "liveness", "FAIL", "down",
                               "2026-11-29T00:00:00+07:00")
        latest = db.latest_verifications(self.conn, "f1")
        self.assertEqual(len(latest), 1)
        self.assertEqual(latest[0]["outcome"], "FAIL")

    def test_record_and_latest_score(self):
        db.upsert_item(self.conn, "f1", "faucet", "F1",
                       "https://a.example", "LIVE", {}, NOW)
        db.record_score(self.conn, "f1", 80, {"grant": 25}, "OK", NOW)
        db.record_score(self.conn, "f1", 60, {"grant": 25}, "CAUTION",
                        "2026-11-29T00:00:00+07:00")
        latest = db.latest_score(self.conn, "f1")
        self.assertEqual(latest["total"], 60)
        self.assertEqual(latest["verdict"], "CAUTION")
        self.assertEqual(latest["components"], {"grant": 25})

    def test_latest_score_none_when_empty(self):
        db.upsert_item(self.conn, "f1", "faucet", "F1",
                       "https://a.example", "LIVE", {}, NOW)
        self.assertIsNone(db.latest_score(self.conn, "f1"))

    def test_item_detail(self):
        db.upsert_item(self.conn, "f1", "faucet", "F1",
                       "https://a.example", "LIVE", {"x": 1}, NOW)
        db.record_verification(self.conn, "f1", "liveness", "PASS", "ok", NOW)
        db.record_score(self.conn, "f1", 90, {"grant": 25}, "OK", NOW)
        detail = db.item_detail(self.conn, "f1")
        self.assertEqual(detail["raw"], {"x": 1})
        self.assertEqual(len(detail["verifications"]), 1)
        self.assertEqual(detail["score"]["total"], 90)

    def test_item_detail_missing_none(self):
        self.assertIsNone(db.item_detail(self.conn, "tidak-ada"))


if __name__ == "__main__":
    unittest.main()
