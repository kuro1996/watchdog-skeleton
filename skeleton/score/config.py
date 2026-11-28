"""Loader konfigurasi domain (domains/*.yaml).

Memakai PyYAML bila tersedia, fallback ke parser subset stdlib
(skeleton/score/yaml_lite.py). Keduanya harus menghasilkan struktur yang
sama untuk file domain kita — tests membandingkannya.
"""

import os

from .yaml_lite import parse_yaml_lite


def load_domain_config(path):
    """Muat satu file konfigurasi domain menjadi dict."""
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    try:
        import yaml  # type: ignore

        data = yaml.safe_load(text)
    except ImportError:
        data = parse_yaml_lite(text)
    if not isinstance(data, dict):
        raise ValueError("konfigurasi domain harus berupa mapping: %s" % path)
    return data


def load_all_domain_configs(domains_dir):
    """Muat semua *.yaml di direktori domains, keyed by nama domain."""
    configs = {}
    for name in sorted(os.listdir(domains_dir)):
        if not name.endswith(".yaml"):
            continue
        domain = name[: -len(".yaml")]
        configs[domain] = load_domain_config(os.path.join(domains_dir, name))
    return configs


def rubric_weights(config):
    """Ambil bobot rubrik dari konfigurasi domain (total harus 100)."""
    weights = config.get("rubric", {}).get("weights", {})
    if not weights:
        raise ValueError("rubric.weights kosong di konfigurasi domain")
    total = sum(weights.values())
    if total != 100:
        raise ValueError("total bobot rubrik harus 100, didapat %s" % total)
    return dict(weights)


def verdict_bands(config):
    """Ambil pita verdict (ok_min, caution_min) dari konfigurasi domain."""
    bands = config.get("rubric", {}).get("verdict_bands", {})
    return {
        "ok_min": int(bands.get("ok_min", 70)),
        "caution_min": int(bands.get("caution_min", 40)),
    }


def required_fields(config):
    """Daftar field yang bila hilang -> verdict NEEDS HUMAN."""
    return list(config.get("rubric", {}).get("required_fields", []))
