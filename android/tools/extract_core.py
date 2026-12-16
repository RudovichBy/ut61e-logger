# -*- coding: utf-8 -*-
"""
Извлечение protocol-ядра в android/ (без изменений десктопа).

ЧИТАЕТ:  <root>/ut61e_driver.py
ПИШЕТ:   только внутри <root>/android/
Десктоп-файлы, версия и CHANGELOG десктопа НЕ затрагиваются.
"""
import re
import sys
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parents[2]          # корень проекта
ANDROID = ROOT / "android"
SRC = ROOT / "ut61e_driver.py"
CORE = ANDROID / "app" / "src" / "main" / "python" / "ut61e_core"
TESTS = ANDROID / "tests"
TODAY = datetime.now().strftime("%Y-%m-%d")
A_VER = "0.1.0"

FRAME_HELPER = '''

# ===== Сборщик кадров (чистый Python, для Android-транспорта) =====
HEADER = b"\\xAB\\xCD"


def feed_frames(buf: bytearray, chunk: bytes) -> list:
    """Добавляет chunk в buf, возвращает список полезных нагрузок кадров.

    Кадр: AB CD LEN <payload...> SUM16(2 байта). LEN включает 2 байта суммы.
    Контрольная сумма = sum(кадр[:-2]) & 0xFFFF.
    Незавершённый кадр остаётся в buf.
    """
    buf.extend(chunk)
    payloads = []
    while True:
        idx = buf.find(HEADER)
        if idx < 0:
            del buf[:max(0, len(buf) - 1)]
            break
        if idx > 0:
            del buf[:idx]
        if len(buf) < 3:
            break
        length = buf[2]
        total = 3 + length
        if len(buf) < total:
            break
        frame = bytes(buf[:total])
        del buf[:total]
        if length < 2:
            continue
        calc = sum(frame[:-2]) & 0xFFFF
        recv = (frame[-2] << 8) | frame[-1]
        if calc == recv:
            payloads.append(frame[3:-2])
    return payloads
'''

TEST_SRC = '''# -*- coding: utf-8 -*-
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
'''


def main():
    if not SRC.exists():
        print(f"❌ Не найден {SRC}")
        sys.exit(1)

    text = SRC.read_text(encoding="utf-8")

    consts = re.findall(
        r"^(?:WCH_VID|WCH_PID|CP2110_VID|CP2110_PID|CMD_GET_DATA)\s*=.*$",
        text, re.MULTILINE)
    m = re.search(r"class Measurement:.*?(?=\nclass BaseDriver:)", text, re.DOTALL)
    if not m:
        print("❌ Класс Measurement не найден в ut61e_driver.py")
        sys.exit(1)
    block = m.group(0)

    protocol = (
        '"""UT61E+ protocol core (pure Python, no Qt / no hid).\n\n'
        'Извлечено из ut61e_driver.py ТОЛЬКО для android/ (десктоп не изменён).\n'
        '"""\n'
        "import decimal\nimport logging\n\n"
        "log = logging.getLogger(__name__)\n\n"
        + "\n".join(consts) + "\n\n"
        + block.rstrip() + "\n"
        + FRAME_HELPER
    )
    try:
        compile(protocol, "protocol.py", "exec")
    except SyntaxError as e:
        print(f"❌ Извлечённый protocol.py не компилируется: {e}")
        sys.exit(1)

    CORE.mkdir(parents=True, exist_ok=True)
    (CORE / "protocol.py").write_text(protocol, encoding="utf-8")
    (CORE / "__init__.py").write_text(
        '"""UT61E+ core package (Android copy)."""\n'
        "from .protocol import (\n"
        "    Measurement, WCH_VID, WCH_PID, CP2110_VID, CP2110_PID,\n"
        "    CMD_GET_DATA, feed_frames,\n"
        ")\n", encoding="utf-8")
    print(f"✅ {CORE / 'protocol.py'}")
    print(f"✅ {CORE / '__init__.py'}")

    TESTS.mkdir(parents=True, exist_ok=True)
    (TESTS / "test_protocol.py").write_text(TEST_SRC, encoding="utf-8")
    print(f"✅ {TESTS / 'test_protocol.py'}")

    # Независимый CHANGELOG Android
    cl = ANDROID / "CHANGELOG.md"
    entry = (f"## [{A_VER}] - {TODAY}\n\n"
             "### ♻️ Ядро\n"
             "- Извлечено protocol-ядро из десктопного ut61e_driver.py (read-only)\n"
             "- Measurement + константы + feed_frames(), без Qt/hid\n"
             "- Десктоп-версия и файлы не изменены\n\n")
    if cl.exists():
        old = cl.read_text(encoding="utf-8")
        mm = re.search(r"^## \[", old, re.MULTILINE)
        new = (old[:mm.start()] + entry + old[mm.start():]) if mm else (old + "\n" + entry)
    else:
        new = "# Changelog (Android)\n\n" + entry
    cl.write_text(new, encoding="utf-8")
    print(f"✅ {cl}")

    print("\n✅ Готово. Десктоп НЕ изменён (проверьте: git status — только android/).")


if __name__ == "__main__":
    main()