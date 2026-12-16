# -*- coding: utf-8 -*-
"""Юнит-тест protocol-ядра Android (без hid / без Qt)."""
import decimal
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app" / "src" / "main" / "python"))
from ut61e_core.protocol import Measurement, feed_frames


def make_payload(display="1.234", mode=2, range_ord=48):
    b = bytearray(14)
    b[0] = mode
    b[1] = range_ord
    b[2:9] = display.ljust(7)[:7].encode("ascii")
    return bytes(b)


def frame(payload):
    ln = len(payload) + 2
    body = bytes([0xAB, 0xCD, ln]) + payload
    s = sum(body) & 0xFFFF
    return body + bytes([s >> 8, s & 0xFF])


def main():
    p = make_payload()
    m = Measurement(p)
    assert m.display == "1.234", m.display
    assert m.value == decimal.Decimal("1.234"), m.value
    assert m.display_unit == "V", m.display_unit
    assert m.mode_str == "DCV", m.mode_str
    assert not m.is_overload

    buf = bytearray()
    assert feed_frames(buf, frame(p)) == [p]

    buf2 = bytearray()
    f = frame(p)
    assert feed_frames(buf2, f[:5]) == []
    assert feed_frames(buf2, f[5:]) == [p]

    print("✅ android protocol tests OK")


if __name__ == "__main__":
    main()
