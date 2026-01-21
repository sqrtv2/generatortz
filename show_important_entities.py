#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Вывод только важных сущностей (упоминания > 1)
"""

import json

with open('vertex_ai_entities.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

all_entities = data.get('all_entities', {})
filtered = sorted(
    [(k, v) for k, v in all_entities.items() if v['total_count'] > 1],
    key=lambda x: x[1]['total_count'],
    reverse=True
)

print("=" * 130)
print(f"🎯 ВАЖНЫЕ СУЩНОСТИ (Упоминаний > 1) | Всего: {len(filtered)} из {len(all_entities)}")
print("=" * 130)
print()
print(f"{'№':<4} | {'Сущность':<45} | {'Тип':<15} | {'Упоминаний':<12} | {'Тональность':<10} | {'Файлы':<3}")
print("-" * 130)

for i, (key, entity) in enumerate(filtered, 1):
    name = entity.get('name', key)[:45]
    entity_type = entity.get('type', 'OTHER')[:15]
    count = entity.get('total_count', 0)
    sentiment = entity.get('sentiments', ['neutral'])[0] if entity.get('sentiments') else 'neutral'
    num_files = len(entity.get('files', []))
    
    print(f"{i:<4} | {name:<45} | {entity_type:<15} | {count:>11} | {sentiment:<10} | {num_files:<3}")

print("=" * 130)
print(f"\nВсего важных сущностей: {len(filtered)} (из 121 общих)")
print(f"Единичные упоминания исключены: {len(all_entities) - len(filtered)} сущностей")
