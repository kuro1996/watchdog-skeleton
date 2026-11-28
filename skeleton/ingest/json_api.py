"""Ingest JSON API: fetch + validasi bentuk payload publik."""

from .fetch import fetch_json


def fetch_api_list(url, timeout=5, retries=1, opener=None):
    """Ambil JSON API yang diharapkan berupa list atau dict berisi list.

    Kembalikan (items, FetchResult). items None bila fetch gagal atau
    bentuk payload tidak dikenali.
    """
    data, result = fetch_json(url, timeout=timeout, retries=retries,
                              opener=opener)
    if data is None:
        return None, result
    if isinstance(data, list):
        return data, result
    if isinstance(data, dict):
        for key in ("items", "results", "data", "programs", "faucets"):
            if isinstance(data.get(key), list):
                return data[key], result
    result.error = "bentuk JSON tidak dikenali (bukan list)"
    return None, result
