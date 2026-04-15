# -*- coding: utf-8 -*-
"""Extract anno_group annotations from Figma XML chunk."""
import json
import re
from pathlib import Path

FRAME_OPEN = re.compile(
    r'^\s*<frame\s+[^>]*?name="([^"]+)"[^>]*?x="([^"]+)"[^>]*?y="([^"]+)"[^>]*?width="([^"]+)"[^>]*?height="([^"]+)"',
    re.MULTILINE,
)
TEXT_NAME = re.compile(r'<text\b[^>]*name="([^"]*)"')
ANNO_OPEN = re.compile(r'<frame\s+[^>]*name="(anno_group_[^"]+)"[^>]*>')


def parse_float(s: str) -> float:
    return float(s.replace(",", "."))


def find_screen_for_anno(
    ax: float,
    ay: float,
    aw: float,
    ah: float,
    screens: list[tuple[str, float, float, float, float]],
) -> str:
    """Match annotation column to the screen frame immediately to its left (smallest positive gap)."""
    best: tuple[float, str] | None = None
    for name, sx, sy, sw, sh in screens:
        overlap_y = min(ay + ah, sy + sh) - max(ay, sy)
        if overlap_y <= 0:
            continue
        right_edge = sx + sw
        gap = ax - right_edge
        if gap < -80 or gap > 3500:
            continue
        score = gap if gap >= 0 else gap + 10000
        if best is None or score < best[0]:
            best = (score, name)
    return best[1] if best else "(unknown)"


def collect_screen_frames(xml: str) -> list[tuple[str, float, float, float, float]]:
    """Screens: U_* artboards and key named overlays (e.g. 조회팝업) used as annotation anchors."""
    screens: list[tuple[str, float, float, float, float]] = []
    for m in FRAME_OPEN.finditer(xml):
        name = m.group(1)
        if not (name.startswith("U_") or name == "조회팝업"):
            continue
        try:
            x, y, w, h = (parse_float(m.group(i)) for i in range(2, 6))
        except ValueError:
            continue
        screens.append((name, x, y, w, h))
    return screens


def extract_anno_groups(full: str, screens: list[tuple[str, float, float, float, float]]) -> list[dict]:

    results: list[dict] = []
    i = 0
    while True:
        m = ANNO_OPEN.search(full, i)
        if not m:
            break
        start = m.start()
        gname = m.group(1)
        hdr = FRAME_OPEN.match(full[start : start + 800])
        if hdr and hdr.group(1) == gname:
            ax, ay, aw, ah = (parse_float(hdr.group(i)) for i in range(2, 6))
        else:
            ax = ay = aw = ah = 0.0

        j = full.find(">", start) + 1
        depth = 1
        k = j
        while depth > 0 and k < len(full):
            next_open = full.find("<frame", k)
            next_close = full.find("</frame>", k)
            if next_close == -1:
                break
            if next_open != -1 and next_open < next_close:
                depth += 1
                k = next_open + 6
            else:
                depth -= 1
                k = next_close + 8
        block = full[start:k]

        text_names: list[str] = []
        for tm in TEXT_NAME.finditer(block):
            t = tm.group(1).strip()
            if t:
                text_names.append(t)

        parent = find_screen_for_anno(ax, ay, aw, ah, screens)
        results.append(
            {
                "anno_group": gname,
                "frame_id_bounds": f"x={ax} y={ay} w={aw} h={ah}",
                "parent_screen": parent,
                "all_text_nodes": text_names,
            }
        )
        i = k
    return results


def pair_titles_descriptions(texts: list[str]) -> list[dict]:
    """Heuristic: numbered '1-1.' style lines are titles; following until next title = description."""
    items: list[dict] = []
    title_re = re.compile(r"^\d+-\d+\.")
    current_title: str | None = None
    desc_parts: list[str] = []

    def flush() -> None:
        nonlocal current_title, desc_parts
        if current_title is None:
            return
        desc = " ".join(desc_parts).strip()
        items.append({"title": current_title, "description": desc})
        current_title = None
        desc_parts = []

    for t in texts:
        if title_re.match(t):
            flush()
            current_title = t
            desc_parts = []
        elif current_title is not None:
            desc_parts.append(t)
        else:
            # Orphan block before first numbered title
            if not items and not current_title:
                current_title = t
                desc_parts = []
            else:
                desc_parts.append(t)
    flush()
    if not items and texts:
        return [{"title": "(전체)", "description": "\n\n".join(texts)}]
    return items


def main() -> None:
    chunk_path = Path(r"C:\puletest\_figma_chunk.txt")
    full = chunk_path.read_text(encoding="utf-8", errors="replace")
    orig = Path(
        r"C:\Users\블루솔루션\.cursor\projects\c-puletest\agent-tools\fb9b7f37-5cbb-465a-a39f-ba9183a51ca9.txt"
    )
    pre = ""
    if orig.exists():
        lines: list[str] = []
        with orig.open(encoding="utf-8", errors="replace") as f:
            for i, line in enumerate(f, 1):
                if i < 30300:
                    continue
                if i >= 30574:
                    break
                lines.append(line)
        pre = "".join(lines)
    orig_lines: list[str] = []
    if orig.exists():
        with orig.open(encoding="utf-8", errors="replace") as f:
            for i, line in enumerate(f, 1):
                if i > 35000:
                    break
                orig_lines.append(line)
    catalog_xml = "".join(orig_lines)
    screens = collect_screen_frames(catalog_xml)

    results = extract_anno_groups(pre + full, screens)

    out: list[dict] = []
    for r in results:
        texts = r["all_text_nodes"]
        out.append(
            {
                "anno_group": r["anno_group"],
                "parent_screen": r["parent_screen"],
                "bounds": r["frame_id_bounds"],
                "annotation_items": pair_titles_descriptions(texts),
                "all_text_nodes": texts,
                "raw_text_node_count": len(texts),
            }
        )

    Path(r"C:\puletest\_anno_extracted.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    # Avoid Windows console encoding issues
    print("wrote", len(out), "groups")


if __name__ == "__main__":
    main()
