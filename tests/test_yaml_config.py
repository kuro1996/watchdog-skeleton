"""Tes parser YAML subset + loader konfigurasi domain."""

import os
import unittest

from skeleton.score.config import (
    load_all_domain_configs,
    load_domain_config,
    required_fields,
    rubric_weights,
    verdict_bands,
)
from skeleton.score.yaml_lite import YamlLiteError, parse_yaml_lite

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOMAINS = os.path.join(ROOT, "domains")


class TestYamlLite(unittest.TestCase):
    def test_scalars(self):
        data = parse_yaml_lite(
            "a: 1\nb: 2.5\nc: true\nd: false\ne: null\nf: hello\ng: 'quoted'\n"
        )
        self.assertEqual(data, {
            "a": 1, "b": 2.5, "c": True, "d": False, "e": None,
            "f": "hello", "g": "quoted",
        })

    def test_nested_mapping(self):
        data = parse_yaml_lite("outer:\n  inner: 3\n  deep:\n    x: y\n")
        self.assertEqual(data, {"outer": {"inner": 3, "deep": {"x": "y"}}})

    def test_plain_list(self):
        data = parse_yaml_lite("items:\n  - a\n  - b\n  - 7\n")
        self.assertEqual(data, {"items": ["a", "b", 7]})

    def test_list_of_mappings(self):
        data = parse_yaml_lite(
            "sources:\n  - id: one\n    url: https://a.example\n"
            "  - id: two\n    url: https://b.example\n"
        )
        self.assertEqual(data["sources"], [
            {"id": "one", "url": "https://a.example"},
            {"id": "two", "url": "https://b.example"},
        ])

    def test_flow_list(self):
        data = parse_yaml_lite('requires: ["alamat testnet", "kyc"]\n')
        self.assertEqual(data["requires"], ["alamat testnet", "kyc"])

    def test_comments_ignored(self):
        data = parse_yaml_lite("# komentar\nkey: value # trailing\n")
        self.assertEqual(data, {"key": "value"})

    def test_empty_document(self):
        self.assertEqual(parse_yaml_lite(""), {})

    def test_tab_indent_rejected(self):
        with self.assertRaises(YamlLiteError):
            parse_yaml_lite("a:\n\tb: 1\n")

    def test_mapping_without_colon_rejected(self):
        with self.assertRaises(YamlLiteError):
            parse_yaml_lite("bukan mapping\n")


class TestDomainConfigs(unittest.TestCase):
    def test_faucet_config_loads(self):
        config = load_domain_config(os.path.join(DOMAINS, "faucet.yaml"))
        self.assertEqual(config["domain"], "faucet")
        self.assertEqual(rubric_weights(config), {
            "grant": 25, "access": 20, "reliability": 25,
            "transparency": 15, "freshness": 15,
        })
        self.assertEqual(verdict_bands(config), {"ok_min": 70, "caution_min": 40})
        self.assertIn("grant", required_fields(config))
        self.assertGreaterEqual(len(config["sources"]), 6)

    def test_bounty_config_loads(self):
        config = load_domain_config(os.path.join(DOMAINS, "bounty.yaml"))
        self.assertEqual(config["domain"], "bounty")
        self.assertEqual(rubric_weights(config), {
            "free_to_submit": 30, "no_kyc": 20, "scope": 20,
            "payout": 15, "liveness": 15,
        })
        self.assertGreaterEqual(len(config["sources"]), 4)

    def test_all_configs_load(self):
        configs = load_all_domain_configs(DOMAINS)
        self.assertEqual(set(configs), {"faucet", "bounty"})

    def test_sources_have_id_name_url(self):
        configs = load_all_domain_configs(DOMAINS)
        for domain, config in configs.items():
            for source in config["sources"]:
                self.assertIn("id", source, domain)
                self.assertIn("name", source, domain)
                self.assertTrue(
                    source["url"].startswith("https://"),
                    "%s: %s" % (domain, source["url"]),
                )

    def test_no_flop_data_anywhere(self):
        # SPEC §4.1: LARANGAN memakai data/contoh FLOP dalam bentuk apa pun.
        configs = load_all_domain_configs(DOMAINS)
        blob = str(configs).lower()
        self.assertNotIn("flop", blob)

    def test_yaml_lite_matches_pyyaml_on_domain_files(self):
        try:
            import yaml
        except ImportError:
            self.skipTest("PyYAML tidak tersedia")
        for name in ("faucet.yaml", "bounty.yaml"):
            path = os.path.join(DOMAINS, name)
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
            self.assertEqual(parse_yaml_lite(text), yaml.safe_load(text), name)


if __name__ == "__main__":
    unittest.main()
