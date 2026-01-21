#!/usr/bin/env python3
"""
Анализ сущностей через Google Cloud Natural Language API
Отправляет спарсенные тексты в Google NLP для извлечения сущностей с salience
"""

import os
import json
from google.cloud import language_v1
from collections import defaultdict
import time

# Аутентификация через key.json
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "key.json"

def analyze_text_entities(text_content, filename):
    """
    Анализирует текст через Google Cloud NLP API
    Возвращает сущности с их типами и важностью (salience)
    """
    
    try:
        # Инициализация клиента
        client = language_v1.LanguageServiceClient()
        
        # Ограничиваем размер текста (API лимит ~100KB)
        if len(text_content) > 90000:
            text_content = text_content[:90000]
        
        # Подготовка документа
        document = language_v1.Document(
            content=text_content,
            type_=language_v1.Document.Type.PLAIN_TEXT,
            language="ru"  # Русский язык
        )
        
        # Запрос к API
        response = client.analyze_entities(request={'document': document})
        
        # Обработка результатов
        entities = []
        for entity in response.entities:
            entity_dict = {
                'name': entity.name,
                'type': language_v1.Entity.Type(entity.type_).name,
                'salience': entity.salience,
                'mentions_count': len(entity.mentions),
                'mentions': []
            }
            
            # Добавляем упоминания
            for mention in entity.mentions:
                entity_dict['mentions'].append({
                    'text': mention.text.content,
                    'type': language_v1.Entity.Type(mention.type_).name
                })
            
            entities.append(entity_dict)
        
        return {
            'filename': filename,
            'status': 'success',
            'entities_count': len(entities),
            'entities': sorted(entities, key=lambda x: x['salience'], reverse=True),
            'language': response.language
        }
    
    except Exception as e:
        return {
            'filename': filename,
            'status': 'error',
            'error': str(e)
        }

def process_all_texts():
    """Обрабатывает все текстовые файлы через Google NLP API"""
    
    parsed_dir = 'parsed_texts_clean'
    files = sorted(os.listdir(parsed_dir))
    
    print("=" * 80)
    print("🔍 АНАЛИЗ СУЩНОСТЕЙ ЧЕРЕЗ GOOGLE CLOUD NATURAL LANGUAGE API")
    print("=" * 80)
    print(f"\n📁 Обработка {len(files)} файлов...\n")
    
    all_results = []
    all_entities = defaultdict(lambda: {'count': 0, 'salience_total': 0, 'sources': set()})
    
    for idx, filename in enumerate(files, 1):
        filepath = os.path.join(parsed_dir, filename)
        
        # Читаем файл
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            text = f.read()
        
        print(f"[{idx:2}/{len(files)}] {filename[:55]:<55} 🔄", end="", flush=True)
        
        # Анализируем через API
        result = analyze_text_entities(text, filename)
        all_results.append(result)
        
        if result['status'] == 'success':
            print(f" ✅ {result['entities_count']} сущностей")
            
            # Собираем статистику
            for entity in result['entities']:
                entity_key = (entity['name'].lower(), entity['type'])
                all_entities[entity_key]['count'] += entity['mentions_count']
                all_entities[entity_key]['salience_total'] += entity['salience']
                all_entities[entity_key]['sources'].add(filename)
                all_entities[entity_key]['type'] = entity['type']
                all_entities[entity_key]['original_name'] = entity['name']
            
            # Небольшая задержка чтобы не перегружать API
            time.sleep(0.5)
        else:
            print(f" ❌ {result['error'][:30]}")
    
    print("\n" + "=" * 80)
    print("📊 РЕЗУЛЬТАТЫ АНАЛИЗА")
    print("=" * 80)
    
    # Сортируем сущности по суммарной важности
    sorted_entities = sorted(
        all_entities.items(),
        key=lambda x: (x[1]['salience_total'], x[1]['count']),
        reverse=True
    )
    
    # Группируем по типам
    entities_by_type = defaultdict(list)
    for (entity_text, entity_type), entity_info in sorted_entities:
        entities_by_type[entity_info['type']].append({
            'name': entity_info['original_name'],
            'count': entity_info['count'],
            'avg_salience': entity_info['salience_total'] / entity_info['count'],
            'total_salience': entity_info['salience_total'],
            'sources': len(entity_info['sources'])
        })
    
    # Выводим результаты по типам
    print("\n🎯 НАЙДЕННЫЕ СУЩНОСТИ ПО ТИПАМ:\n")
    
    type_names = {
        'UNKNOWN': '❓ НЕИЗВЕСТНО',
        'PERSON': '👤 ЛЮДИ',
        'LOCATION': '📍 МЕСТА',
        'ORGANIZATION': '🏢 ОРГАНИЗАЦИИ',
        'EVENT': '📅 СОБЫТИЯ',
        'WORK_OF_ART': '🎨 ПРОИЗВЕДЕНИЯ',
        'CONSUMER_GOOD': '📦 ТОВАРЫ',
        'OTHER': '📌 ПРОЧЕЕ',
        'NUMBER': '🔢 ЧИСЛА'
    }
    
    for entity_type in sorted(entities_by_type.keys()):
        entities = sorted(
            entities_by_type[entity_type],
            key=lambda x: x['total_salience'],
            reverse=True
        )
        
        display_name = type_names.get(entity_type, entity_type)
        print(f"\n{display_name} ({len(entities)} уникальных):")
        print(f"  {'№':<3} {'Сущность':<35} {'Count':<6} {'Avg Salience':<13} {'Sources':<8}")
        print("  " + "─" * 75)
        
        for i, entity in enumerate(entities[:20], 1):
            salience_bar = "▓" * int(entity['avg_salience'] * 50)
            print(f"  {i:<3} {entity['name']:<35} {entity['count']:>5} │ {entity['avg_salience']:>6.4f}    │ {entity['sources']:>2}     │ {salience_bar}")
        
        if len(entities) > 20:
            print(f"  ... и еще {len(entities) - 20} сущностей")
    
    # Топ-25 сущности по важности
    print(f"\n" + "=" * 80)
    print("🏆 ТОП-25 СУЩНОСТЕЙ ПО ВАЖНОСТИ (Salience):\n")
    print(f"  {'№':<3} {'Сущность':<30} {'Тип':<15} {'Salience':<12} {'Count':<6} {'Sources':<8}")
    print("  " + "─" * 80)
    
    for i, ((entity_text, entity_type), entity_info) in enumerate(sorted_entities[:25], 1):
        avg_salience = entity_info['salience_total'] / entity_info['count']
        type_display = entity_info['type'][:14]
        salience_bar = "▓" * int(avg_salience * 40)
        
        print(f"  {i:<3} {entity_info['original_name']:<30} {type_display:<15} {avg_salience:>6.4f}    │ {entity_info['count']:>4} │ {len(entity_info['sources']):>2}    │ {salience_bar}")
    
    # Статистика
    print(f"\n" + "=" * 80)
    print("📈 ОБЩАЯ СТАТИСТИКА:\n")
    
    total_unique_entities = len(all_entities)
    total_mentions = sum(e['count'] for e in all_entities.values())
    avg_salience = sum(e['salience_total'] for e in all_entities.values()) / total_unique_entities if total_unique_entities > 0 else 0
    
    print(f"  Файлов обработано:        {sum(1 for r in all_results if r['status'] == 'success')}/{len(files)}")
    print(f"  Найдено уникальных сущностей:  {total_unique_entities}")
    print(f"  Всего упоминаний:         {total_mentions}")
    print(f"  Средний Salience:         {avg_salience:.4f}")
    print(f"  Типов сущностей:         {len(entities_by_type)}")
    
    # Сохраняем результаты
    output = {
        'summary': {
            'total_files': len(files),
            'successfully_processed': sum(1 for r in all_results if r['status'] == 'success'),
            'total_unique_entities': total_unique_entities,
            'total_entity_mentions': total_mentions,
            'average_salience': avg_salience,
            'entity_types_found': len(entities_by_type)
        },
        'entities_by_type': {
            entity_type: entities_by_type[entity_type]
            for entity_type in sorted(entities_by_type.keys())
        },
        'top_entities': [
            {
                'name': entity_info['original_name'],
                'type': entity_info['type'],
                'count': entity_info['count'],
                'avg_salience': entity_info['salience_total'] / entity_info['count'],
                'total_salience': entity_info['salience_total'],
                'sources': len(entity_info['sources'])
            }
            for (_, _), entity_info in sorted_entities[:100]
        ],
        'raw_results': all_results
    }
    
    # Сохраняем JSON
    with open('google_nlp_entities_analysis.json', 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    
    print(f"\n" + "=" * 80)
    print(f"💾 РЕЗУЛЬТАТЫ СОХРАНЕНЫ:")
    print(f"  📄 google_nlp_entities_analysis.json")
    print("=" * 80)

if __name__ == '__main__':
    try:
        process_all_texts()
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        print("\n⚠️  Убедитесь, что:")
        print("  1. Файл key.json находится в текущей директории")
        print("  2. key.json содержит корректные credentials")
        print("  3. Google Cloud Natural Language API включена в проекте")
