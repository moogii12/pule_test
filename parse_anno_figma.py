# -*- coding: utf-8 -*-
import json
import re

path = r"C:\Users\블루솔루션\.cursor\projects\c-puletest\agent-tools\fb9b7f37-5cbb-465a-a39f-ba9183a51ca9.txt"
start, end = 70000, 89152  # 1-based inclusive (19153 lines)

frame_open_re = re.compile(
    r'^  <frame id="([^"]+)" name="([^"]+)" x="([^"]+)" y="([^"]+)"'
)

screen_frames = []
slice_lines = []
with open(path, "r", encoding="utf-8", errors="replace") as f:
    for i, line in enumerate(f, start=1):
        if start <= i <= end:
            slice_lines.append(line)
        m = frame_open_re.match(line)
        if not m:
            continue
        fid, name, xs, ys = m.groups()
        if name.startswith("anno_group"):
            continue
        try:
            xf = float(xs)
            yf = float(ys)
        except ValueError:
            continue
        screen_frames.append((xf, yf, name, fid))

text = "".join(slice_lines)

def nearest_screen(y: float, x: float):
    if not screen_frames:
        return None
    same_y = [sf for sf in screen_frames if abs(sf[1] - y) < 0.5]
    if not same_y:
        min_dy = min(abs(sf[1] - y) for sf in screen_frames)
        same_y = [sf for sf in screen_frames if abs(sf[1] - y) <= min_dy + 1e-6]
    if len(same_y) == 1:
        return same_y[0][2]
    same_y.sort(key=lambda s: abs(s[0] - x))
    return same_y[0][2]


anno_pattern = re.compile(
    r'^  <frame id="([^"]+)" name="(anno_group_[^"]+)" x="([^"]+)" y="([^"]+)"[^>]*>',
    re.M,
)

raw_opens = len(
    re.findall(r'^  <frame id="[^"]+" name="anno_group_', text, re.M)
)

results = []
for m in anno_pattern.finditer(text):
    fid, aname, xs, ys = m.groups()
    try:
        xa, ya = float(xs), float(ys)
    except ValueError:
        xa, ya = 0.0, 0.0

    chunk = text[m.start() :]
    lines_chunk = chunk.split("\n")
    depth = 0
    end_rel = None
    for li, line in enumerate(lines_chunk):
        if li == 0:
            depth = 1
            continue
        opens = len(re.findall(r"<frame\s", line))
        closes = line.count("</frame>")
        depth += opens - closes
        if li > 0 and depth <= 0:
            end_rel = m.start() + len("\n".join(lines_chunk[: li + 1]))
            if li < len(lines_chunk) - 1:
                end_rel += 1
            break
    if end_rel is None:
        end_rel = len(text)
    block = text[m.start() : end_rel]
    texts = re.findall(r'<text\s+id="[^"]+"\s+name="([^"]*)"', block)
    parent = nearest_screen(ya, xa)
    line_num = start + text[: m.start()].count("\n")
    results.append(
        {
            "source_line": line_num,
            "anno_frame_id": fid,
            "anno_group_name": aname,
            "position": {"x": xs, "y": ys},
            "associated_screen_frame": parent,
            "text_nodes": texts,
        }
    )

out_path = r"c:\puletest\anno_extract_result.json"
with open(out_path, "w", encoding="utf-8") as out:
    json.dump(results, out, ensure_ascii=False, indent=2)
print("---COUNT---", len(results), "raw_opens", raw_opens)
print("Wrote", out_path)
