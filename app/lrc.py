import re
from dataclasses import dataclass

_lrc_time = re.compile(r"\[(\d{1,2}):(\d{1,2}(?:\.\d{1,3})?)\]")
_offset = re.compile(r"^\s*\[offset\s*:\s*(-?\d+)\s*\]\s*$", re.I)

@dataclass
class LineEvent:
    t: float
    text: str

def parse_lrc(path: str):
    ev, off = [], 0
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        for raw in f:
            s = raw.rstrip("\n")
            m = _offset.match(s)
            if m:
                off = int(m.group(1)); continue
            ts = list(_lrc_time.finditer(s))
            if not ts: continue
            txt = _lrc_time.sub("", s).strip()
            for tm in ts:
                mm = int(tm.group(1)); ss = float(tm.group(2))
                ev.append(LineEvent(t=mm*60+ss, text=txt))
    if off:
        shift = off/1000.0
        for e in ev:
            e.t = max(0.0, e.t + shift)
    ev.sort(key=lambda x: x.t)
    return ev
