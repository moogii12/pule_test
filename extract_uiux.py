import re

with open(r'C:\Users\블루솔루션\.cursor\projects\c-puletest\agent-tools\7db0c964-25bb-4129-896e-36f7f7ce5d30.txt', 'r', encoding='utf-8') as f:
    lines = f.readlines()

results = {}
current_section = ''

for i, line in enumerate(lines):
    m = re.search(r'<section id="[^"]+" name="([^"]+)"', line)
    if m:
        current_section = m.group(1)
        if current_section not in results:
            results[current_section] = {'frames': [], 'texts': [], 'instances': []}
        continue

    if current_section:
        fm = re.search(r'<frame id="[^"]+" name="([^"]+)"', line)
        if fm:
            name = fm.group(1)
            if name not in results[current_section]['frames']:
                results[current_section]['frames'].append(name)

        tm = re.search(r'<text id="[^"]+" name="([^"]+)"', line)
        if tm:
            name = tm.group(1)
            if name not in results[current_section]['texts']:
                results[current_section]['texts'].append(name)

        im = re.search(r'<instance id="[^"]+" name="([^"]+)"', line)
        if im:
            name = im.group(1)
            if name not in results[current_section]['instances']:
                results[current_section]['instances'].append(name)

# Write summary
with open(r'C:\puletest\uiux_structure.txt', 'w', encoding='utf-8') as f:
    for section, data in results.items():
        f.write(f'\n### {section}\n')
        key_frames = [n for n in data['frames'][:40] if not n.startswith('_') and len(n) > 2]
        key_texts = [n for n in data['texts'][:30] if len(n) > 1 and n not in ('Text', 'Label')]
        key_instances = list(dict.fromkeys([n for n in data['instances'][:20] if not n.startswith('.')]))
        f.write(f'Frames: {" / ".join(key_frames[:20])}\n')
        f.write(f'Texts: {" / ".join(key_texts[:20])}\n')
        f.write(f'Components: {" / ".join(key_instances[:15])}\n')

print(f'Done. Total sections: {len(results)}')
