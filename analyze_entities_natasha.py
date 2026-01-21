#!/usr/bin/env python3
"""
Извлекает сущности с помощью Natasha (NER) и сохраняет отчеты:
- natasha_entities.json
- NATASHA_REPORT.txt
"""

import json
import os
from collections import defaultdict

import pymorphy2

from natasha import Segmenter, NewsEmbedding, NewsNERTagger, Doc

PARSED_DIR = 'parsed_texts_clean'
OUTPUT_JSON = 'natasha_entities.json'
OUTPUT_REPORT = 'NATASHA_REPORT.txt'
MIN_MENTIONS = 6


def analyze_natasha():
    if not os.path.exists(PARSED_DIR):
        print(f"❌ Не найдена папка: {PARSED_DIR}")
        return False

    files = sorted([f for f in os.listdir(PARSED_DIR) if f.endswith('.txt')])
    if not files:
        print(f"❌ Нет файлов для анализа в {PARSED_DIR}")
        return False

    segmenter = Segmenter()
    emb = NewsEmbedding()
    ner_tagger = NewsNERTagger(emb)
    morph = pymorphy2.MorphAnalyzer()

    entities = defaultdict(lambda: {
        'name': '',
        'type': '',
        'mentions': 0,
        'files': set()
    })

    total_files = 0

    for filename in files:
        total_files += 1
        filepath = os.path.join(PARSED_DIR, filename)
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            text = f.read()

        doc = Doc(text)
        doc.segment(segmenter)
        doc.tag_ner(ner_tagger)

        for span in doc.spans:
            name = span.text.strip()
            if not name:
                continue
            # Нормализация: лемматизируем токены и приводим к единому виду
            tokens = name.split()
            lemmas = []
            for token in tokens:
                parse = morph.parse(token)[0]
                lemmas.append(parse.normal_form)
            normalized = " ".join(lemmas)
            key = normalized.lower()
            entities[key]['name'] = normalized
            entities[key]['type'] = span.type
            entities[key]['mentions'] += 1
            entities[key]['files'].add(filename)

    # сериализация
    entities_list = []
    for item in entities.values():
        entities_list.append({
            'name': item['name'],
            'type': item['type'],
            'mentions': item['mentions'],
            'files': sorted(item['files'])
        })

    entities_list.sort(key=lambda x: x.get('mentions', 0), reverse=True)
    filtered_entities = [e for e in entities_list if e.get('mentions', 0) >= MIN_MENTIONS]

    with open(OUTPUT_JSON, 'w', encoding='utf-8') as f:
        json.dump({
            'total_files': total_files,
            'total_entities': len(entities_list),
            'filtered_min_mentions': MIN_MENTIONS,
            'filtered_entities': filtered_entities,
            'entities': entities_list
        }, f, ensure_ascii=False, indent=2)

    # текстовый отчет
    lines = []
    lines.append("=" * 80)
    lines.append("🔎 ОТЧЕТ NATASHA (NER)")
    lines.append("=" * 80)
    lines.append(f"Файлов: {total_files}")
    lines.append(f"Уникальных сущностей: {len(entities_list)}")
    lines.append(f"Сущностей с упоминаний ≥ {MIN_MENTIONS}: {len(filtered_entities)}")
    lines.append("")
    lines.append(f"ТОП-30 сущностей (фильтр ≥ {MIN_MENTIONS}):")
    for i, e in enumerate(filtered_entities[:30], 1):
        lines.append(f"{i:2}. {e['name']} | {e['type']} | {e['mentions']} упом.")

    report = "\n".join(lines)
    with open(OUTPUT_REPORT, 'w', encoding='utf-8') as f:
        f.write(report)

    print(report)
    print(f"\n✅ JSON: {OUTPUT_JSON}")
    print(f"✅ TXT: {OUTPUT_REPORT}")
    return True


if __name__ == '__main__':
    analyze_natasha()
