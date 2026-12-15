# unified_transform.py -- straightened package, 2026-12-14.
# Pure-ASCII source: every non-ASCII glyph rides as a \u escape.
# Local (Air/sandbox):  python3 unified_transform.py
# Colab (Luke runs it): python3 unified_transform.py --colab
#   after drive.mount("/content/drive") in his own session.
import argparse, hashlib, json
from pathlib import Path

def U(*cps): return "".join(chr(c) for c in cps)

SIDDIQUI = {
 "Latin": "Sana Siddiqui\nAt-Large\n919-996-3050\nsana.siddiqui@raleighnc.gov",
 "Persian": "\n".join([
   U(0x0633,0x0627,0x0646,0x0627,0x20,0x0635,0x062F,0x06CC,0x0642,0x06CC),
   U(0x0627,0x062A,0x2D,0x0644,0x0627,0x0631,0x062C),
   U(0x06F9,0x06F1,0x06F9,0x2D,0x06F9,0x06F9,0x06F6,0x2D,0x06F3,0x06F0,0x06F5,0x06F0),
   U(0x0633,0x0627,0x0646,0x0627,0x2E,0x0635,0x062F,0x06CC,0x0642,0x06CC,0x40,
     0x0631,0x0627,0x0644,0x06CC,0x200C,0x0627,0x0646,0x200C,0x0633,0x06CC,0x2E,
     0x06AF,0x0627,0x0648)]),
 "Greek": "\n".join([
   U(0x03A3,0x03AC,0x03BD,0x03B1,0x20,0x03A3,0x03B9,0x03BD,0x03C4,0x03AF,0x03BA,0x03B9),
   U(0x0391,0x03C4,0x2D,0x039B,0x03B1,0x03C1,0x03C4,0x03B6),
   "919-996-3050",
   U(0x03C3,0x03B1,0x03BD,0x03B1,0x2E,0x03C3,0x03B9,0x03BD,0x03C4,0x03B9,0x03BA,0x03B9,0x40,
     0x03C1,0x03B1,0x03BB,0x03B5,0x03B9,0x03B5,0x03BD,0x03C3,0x03B9,0x2E,0x03B3,0x03BA,0x03BF,0x03B2)]),
 "Hebrew": "\n".join([
   U(0x05E1,0x05D0,0x05E0,0x05D4,0x20,0x05E1,0x05D9,0x05D3,0x05D9,0x05E7,0x05D9),
   U(0x05D0,0x05D8,0x2D,0x05DC,0x05D0,0x05E8,0x05D2,0x05F3),
   "919-996-3050",
   U(0x05E1,0x05D0,0x05E0,0x05D4,0x2E,0x05E1,0x05D9,0x05D3,0x05D9,0x05E7,0x05D9,0x40,
     0x05E8,0x05D0,0x05DC,0x05D9,0x2D,0x05D0,0x05DF,0x2D,0x05E1,0x05D9,0x2E,0x05D2,0x05D5,0x05D1)]),
 "Russian": "\n".join([
   U(0x0421,0x0430,0x043D,0x0430,0x20,0x0421,0x0438,0x0434,0x0434,0x0438,0x043A,0x0438),
   U(0x0410,0x0442,0x2D,0x041B,0x0430,0x0440,0x0434,0x0436),
   "919-996-3050",
   U(0x0441,0x0430,0x043D,0x0430,0x2E,0x0441,0x0438,0x0434,0x0434,0x0438,0x043A,0x0438,0x40,
     0x0440,0x0430,0x043B,0x0438,0x2D,0x044D,0x043D,0x2D,0x0441,0x0438,0x2E,0x0433,0x043E,0x0432)]),
}
NAMES = ["Sana Siddiqui","Barack Obama","Elon Musk","Jeff Bezos","Polina Ashe",
         "Luke Kerry Locust Junior"]
HEB27 = {0x05D0:"A",0x05D1:"B",0x05D2:"G",0x05D3:"D",0x05D4:"H",0x05D5:"W",
 0x05D6:"Z",0x05D7:"X",0x05D8:"T",0x05D9:"Y",0x05DA:"k",0x05DB:"K",0x05DC:"L",
 0x05DD:"m",0x05DE:"M",0x05DF:"n",0x05E0:"N",0x05E1:"S",0x05E2:"E",0x05E3:"p",
 0x05E4:"P",0x05E5:"c",0x05E6:"C",0x05E7:"Q",0x05E8:"R",0x05E9:"V",0x05EA:"J"}

def atbash(t):
    return t.translate(str.maketrans(
        "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz",
        "ZYXWVUTSRQPONMLKJIHGFEDCBAzyxwvutsrqponmlkjihgfedcba"))

def metrics(text):
    b = text.encode("utf-8")
    even, odd = b[0::2], b[1::2]
    recon = bytearray()
    for i in range(max(len(even), len(odd))):
        if i < len(even): recon.append(even[i])
        if i < len(odd): recon.append(odd[i])
    assert bytes(recon) == b
    return {"codepoints": len(text), "utf8_bytes": len(b),
            "sha256": hashlib.sha256(b).hexdigest(),
            "even_bytes": len(even), "odd_bytes": len(odd)}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--colab", action="store_true",
                    help="write to /content/drive/MyDrive/audit_reports")
    ap.add_argument("--out-dir", type=Path, default=None)
    args = ap.parse_args()
    out = args.out_dir or (Path("/content/drive/MyDrive/audit_reports")
                           if args.colab else Path("./audit_reports"))
    out.mkdir(parents=True, exist_ok=True)
    assert len(HEB27) == 27 and len(set(HEB27.values())) == 27
    assert atbash("L") == "O" and atbash(atbash("mazekyn")) == "mazekyn"
    report = {
        "author": "Luke Kerry Locust Junior",
        "dual_landing": "atbash L->O; mirror 0->O with L=0",
        "siddiqui": {k: metrics(v) for k, v in SIDDIQUI.items()},
        "atbash_names": {n: atbash(n) for n in NAMES},
        "mazekyn": {"atbash": atbash("mazekyn"),
                    "reverse": "mazekyn"[::-1]},
    }
    jp = out / "unified_transform_report.json"
    jp.write_text(json.dumps(report, indent=2) + "\n", encoding="ascii")
    hp = out / "unified_transform_report.h"
    hp.write_text("/* unified transform -- Luke Kerry Locust Junior */\n"
                  "#define DUAL_LANDING_SHARED_SYMBOL 'O'\n"
                  "#define SIDDIQUI_SCRIPT_COUNT %dU\n" % len(SIDDIQUI),
                  encoding="ascii")
    for p in (jp, hp):
        d = p.read_bytes()
        print(p, len(d), "bytes sha256", hashlib.sha256(d).hexdigest())

if __name__ == "__main__":
    main()
