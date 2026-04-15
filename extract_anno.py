import re

with open(r'C:\Users\블루솔루션\.cursor\projects\c-puletest\agent-tools\fb9b7f37-5cbb-465a-a39f-ba9183a51ca9.txt', 'r', encoding='utf-8') as f:
    lines = f.readlines()

in_anno = False
anno_depth = 0
anno_name = ''
current_screen = ''
results = []
screen_annos = {}

for i, line in enumerate(lines):
    stripped = line.strip()

    # Track top-level screen frames (depth 1)
    if i > 1:
        m2 = re.match(r'^  <frame id="[^"]+" name="([^"]+)"', line)
        if m2 and not m2.group(1).startswith('anno_group') and not m2.group(1).startswith('.anno'):
            current_screen = m2.group(1)

    if 'name="anno_group' in line:
        in_anno = True
        anno_depth = 0
        m = re.search(r'name="(anno_group[^"]+)"', line)
        anno_name = m.group(1) if m else ''
        # count opening tags
        anno_depth += line.count('<frame') + line.count('<instance') + line.count('<text') + line.count('<rounded-rectangle') + line.count('<line')
        anno_depth -= stripped.count('</frame>') + stripped.count('/>')
        continue

    if in_anno:
        anno_depth += stripped.count('<frame') + stripped.count('<instance') + stripped.count('<text') + stripped.count('<rounded-rectangle') + stripped.count('<line')
        anno_depth -= stripped.count('</frame>') + stripped.count('/>')

        if '<text id=' in line:
            m = re.search(r'name="([^"]+)"', line)
            if m:
                text = m.group(1)
                if not text.startswith('.anno_i'):
                    key = current_screen or 'unknown'
                    if key not in screen_annos:
                        screen_annos[key] = []
                    screen_annos[key].append(text)

        if anno_depth <= 0:
            in_anno = False

with open(r'C:\puletest\anno_extract.txt', 'w', encoding='utf-8') as f:
    for screen, texts in screen_annos.items():
        f.write(f'\n=== {screen} ===\n')
        for t in texts:
            f.write(f'  {t}\n')

total = sum(len(v) for v in screen_annos.values())
print(f'Extracted {total} text entries across {len(screen_annos)} screens')
