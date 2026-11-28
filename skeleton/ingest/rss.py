"""Ingest RSS/Atom: parse feed publik menjadi daftar item sederhana.

Tanpa fetch di sini — pemanggil memakai skeleton.ingest.fetch lalu
meneruskan teks XML ke parse_feed. Pure function, mudah dites dengan
fixture lokal.
"""

import xml.etree.ElementTree as ET


def parse_feed(xml_text):
    """Parse teks RSS 2.0 atau Atom menjadi list dict.

    Tiap item: {"title", "link", "published", "summary"}.
    XML rusak -> ValueError.
    """
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as err:
        raise ValueError("feed XML tidak valid: %s" % err) from err

    tag = _local(root.tag)
    if tag == "rss":
        return _parse_rss(root)
    if tag == "feed":
        return _parse_atom(root)
    raise ValueError("format feed tidak dikenal: root <%s>" % tag)


def _local(tag):
    return tag.rsplit("}", 1)[-1]


def _text(element, name, default=""):
    child = element.find(name)
    if child is None:
        # Cari tanpa memperhatikan namespace.
        for sub in element:
            if _local(sub.tag) == name:
                child = sub
                break
    if child is None or child.text is None:
        return default
    return child.text.strip()


def _parse_rss(root):
    items = []
    channel = root.find("channel")
    entries = channel.findall("item") if channel is not None else []
    for entry in entries:
        items.append({
            "title": _text(entry, "title"),
            "link": _text(entry, "link"),
            "published": _text(entry, "pubDate"),
            "summary": _text(entry, "description"),
        })
    return items


def _parse_atom(root):
    items = []
    for entry in root:
        if _local(entry.tag) != "entry":
            continue
        link = ""
        for sub in entry:
            if _local(sub.tag) == "link":
                link = sub.get("href", "") or _text(sub, "")
                break
        items.append({
            "title": _text(entry, "title"),
            "link": link,
            "published": _text(entry, "updated") or _text(entry, "published"),
            "summary": _text(entry, "summary"),
        })
    return items
