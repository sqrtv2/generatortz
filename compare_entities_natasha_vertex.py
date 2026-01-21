#!/usr/bin/env python3
"""
Сравнение сущностей Natasha vs Vertex AI
Вывод: COMPARISON_NATASHA_VERTEX.txt и comparison_natasha_vertex.json
"""

import json

VERTEX_FILE = 'vertex_ai_entities.json'
NATASHA_FILE = 'natasha_entities.json'
OUT_TXT = 'COMPARISON_NATASHA_VERTEX.txt'
OUT_JSON = 'comparison_natasha_vertex.json'


def load_vertex():
    with open(VERTEX_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    entities = data.get('entities', [])
    if not entities:
        entities = list(data.get('all_entities', {}).values())
    names = {e.get('name', '').strip().lower() for e in entities if e.get('name')}
    return names


def load_natasha():
    with open(NATASHA_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    entities = data.get('entities', [])
    names = {e.get('name', '').strip().lower() for e in entities if e.get('name')}
    return names


def main():
    v = load_vertex()
    n = load_natasha()

    common = sorted(v & n)
    only_v = sorted(v - n)
    only_n = sorted(n - v)

    report = []
    report.append("=" * 80)
    report.append("🔬 СРАВНЕНИЕ СУЩНОСТЕЙ: NATASHA vs VERTEX AI")
    report.append("=" * 80)
    report.append(f"Vertex AI: {len(v)} сущностей")
    report.append(f"Natasha: {len(n)} сущностей")
    report.append(f"Пересечение: {len(common)}")
    report.append("")
    report.append("ТОП-50 пересечений:")
    for item in common[:50]:
        report.append(f"- {item}")

    report.append("")
    report.append("ТОП-50 только Vertex AI:")
    for item in only_v[:50]:
        report.append(f"- {item}")

    report.append("")
    report.append("ТОП-50 только Natasha:")
    for item in only_n[:50]:
        report.append(f"- {item}")

    text = "\n".join(report)
    with open(OUT_TXT, 'w', encoding='utf-8') as f:
        f.write(text)

    with open(OUT_JSON, 'w', encoding='utf-8') as f:
        json.dump({
            'vertex_count': len(v),
            'natasha_count': len(n),
            'common': common,
            'only_vertex': only_v,
            'only_natasha': only_n
        }, f, ensure_ascii=False, indent=2)

    print(text)
    print(f"\n✅ TXT: {OUT_TXT}")
    print(f"✅ JSON: {OUT_JSON}")


if __name__ == '__main__':
    main()
