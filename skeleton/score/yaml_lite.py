"""Parser YAML subset (stdlib-only) untuk file konfigurasi domain.

Mendukung subset yang dipakai domains/*.yaml:
- mapping bersarang lewat indentasi (spasi)
- list dengan "- " (termasuk list berisi mapping)
- skalar: string (polos atau dikutip), int, float, true/false, null
- flow list sederhana: ["a", "b"]
- komentar "#" di luar string

Ini BUKAN parser YAML umum. Bila PyYAML tersedia, loader utama
(skeleton/score/config.py) memakai PyYAML dan memakai parser ini hanya
sebagai fallback — dan tests membandingkan keduanya pada file domain.
"""

import re

_INT_RE = re.compile(r"^-?\d+$")
_FLOAT_RE = re.compile(r"^-?\d+\.\d+([eE][+-]?\d+)?$")


class YamlLiteError(ValueError):
    """Dilempar bila struktur YAML subset tidak bisa diparse."""


def _strip_comment(line):
    """Hapus komentar '#' yang berada di luar string berquote."""
    in_single = False
    in_double = False
    for i, ch in enumerate(line):
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == "#" and not in_single and not in_double:
            return line[:i].rstrip()
    return line.rstrip()


def _parse_scalar(raw):
    raw = raw.strip()
    if raw in ("", "~", "null", "Null", "NULL"):
        return None
    if raw in ("true", "True", "TRUE"):
        return True
    if raw in ("false", "False", "FALSE"):
        return False
    if len(raw) >= 2 and raw[0] == '"' and raw[-1] == '"':
        return raw[1:-1].replace('\\"', '"').replace("\\\\", "\\")
    if len(raw) >= 2 and raw[0] == "'" and raw[-1] == "'":
        return raw[1:-1].replace("''", "'")
    if raw.startswith("[") and raw.endswith("]"):
        inner = raw[1:-1].strip()
        if not inner:
            return []
        return [_parse_scalar(part) for part in _split_flow(inner)]
    if _INT_RE.match(raw):
        return int(raw)
    if _FLOAT_RE.match(raw):
        return float(raw)
    return raw


def _split_flow(text):
    """Pisah item flow list dengan memperhatikan quote."""
    parts, buf, in_single, in_double = [], [], False, False
    for ch in text:
        if ch == "'" and not in_double:
            in_single = not in_single
            buf.append(ch)
        elif ch == '"' and not in_single:
            in_double = not in_double
            buf.append(ch)
        elif ch == "," and not in_single and not in_double:
            parts.append("".join(buf).strip())
            buf = []
        else:
            buf.append(ch)
    if buf:
        parts.append("".join(buf).strip())
    return parts


def _indent_of(line):
    return len(line) - len(line.lstrip(" "))


def parse_yaml_lite(text):
    """Parse teks YAML subset menjadi dict Python."""
    lines = []
    for raw in text.splitlines():
        if "\t" in raw[: len(raw) - len(raw.lstrip())]:
            raise YamlLiteError("tab tidak diizinkan untuk indentasi")
        stripped = _strip_comment(raw)
        if not stripped.strip():
            continue
        lines.append((_indent_of(stripped), stripped.strip()))
    if not lines:
        return {}
    parsed, _ = _parse_block(lines, 0, lines[0][0])
    return parsed


def _parse_block(lines, start, indent):
    """Parse satu blok (mapping atau list) pada indentasi tertentu."""
    if start >= len(lines):
        return None, start
    first_indent, first_text = lines[start]
    if first_indent < indent:
        return None, start
    if first_text.startswith("- ") or first_text == "-":
        return _parse_list(lines, start, first_indent)
    return _parse_mapping(lines, start, first_indent)


def _parse_mapping(lines, start, indent):
    result = {}
    i = start
    while i < len(lines):
        cur_indent, text = lines[i]
        if cur_indent < indent:
            break
        if cur_indent > indent:
            raise YamlLiteError("indentasi tidak konsisten di baris: %r" % text)
        if text.startswith("- "):
            break
        if ":" not in text:
            raise YamlLiteError("baris mapping tanpa ':' -> %r" % text)
        key, _, rest = text.partition(":")
        key = key.strip()
        rest = rest.strip()
        if not key:
            raise YamlLiteError("kunci kosong di baris: %r" % text)
        if rest:
            result[key] = _parse_scalar(rest)
            i += 1
        else:
            # Nilai bersarang di baris berikut (mapping/list) atau null.
            if i + 1 < len(lines) and lines[i + 1][0] > indent:
                value, i = _parse_block(lines, i + 1, lines[i + 1][0])
                result[key] = value
            else:
                result[key] = None
                i += 1
    return result, i


def _parse_list(lines, start, indent):
    result = []
    i = start
    while i < len(lines):
        cur_indent, text = lines[i]
        if cur_indent < indent or not (text.startswith("- ") or text == "-"):
            break
        if cur_indent > indent:
            raise YamlLiteError("indentasi list tidak konsisten: %r" % text)
        item_text = text[1:].strip()
        if not item_text:
            # Item list bersarang di baris berikut.
            if i + 1 < len(lines) and lines[i + 1][0] > indent:
                value, i = _parse_block(lines, i + 1, lines[i + 1][0])
                result.append(value)
            else:
                result.append(None)
                i += 1
            continue
        if ":" in item_text and not item_text.startswith(('"', "'")):
            # Item list berupa mapping inline: "- key: value"
            # Perlakukan sebagai mapping satu baris + lanjutannya.
            sub_lines = [(indent + 2, item_text)]
            j = i + 1
            while j < len(lines) and lines[j][0] > indent:
                sub_lines.append(lines[j])
                j += 1
            value, _ = _parse_mapping(sub_lines, 0, indent + 2)
            result.append(value)
            i = j
        else:
            result.append(_parse_scalar(item_text))
            i += 1
    return result, i
