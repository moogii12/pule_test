# -*- coding: utf-8 -*-
import re
from pathlib import Path

path = Path(
    r"C:\Users\블루솔루션\.cursor\projects\c-puletest\agent-tools\fb9b7f37-5cbb-465a-a39f-ba9183a51ca9.txt"
)
FRAME_OPEN = re.compile(
    r'^\s*<frame\s+[^>]*?name="([^"]+)"[^>]*?x="([^"]+)"[^>]*?y="([^"]+)"[^>]*?width="([^"]+)"[^>]*?height="([^"]+)"',
    re.MULTILINE,
)


def pf(s: str) -> float:
    return float(s.replace(",", "."))


screens = []
with path.open(encoding="utf-8", errors="replace") as f:
    for i, line in enumerate(f, 1):
        if i >= 30574:
            break
        m = FRAME_OPEN.match(line)
        if not m:
            continue
        name = m.group(1)
        if not name.startswith("U_"):
            continue
        try:
            x, y, w, h = (pf(m.group(j)) for j in range(2, 6))
        except ValueError:
            continue
        screens.append((i, name, x, y, w, h))

for s in screens[-30:]:
    print(s)
