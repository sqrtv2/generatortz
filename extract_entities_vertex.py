#!/usr/bin/env python3
"""
Анализ сущностей через Google Vertex AI (Gemini 2.0 Flash)
Используется для дополнительного извлечения сущностей и анализа тональности
"""

import vertexai
from vertexai.generative_models import GenerativeModel, GenerationConfig
import json
import os
from pathlib import Path

# --- НАСТРОЙКИ ---
PROJECT_ID = "elite-magpie-484909-t6"
LOCATION = "us-central1"

# Аутентификация
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "key.json"

def extract_entities_from_text(text_content, max_length=8000):
    """
    Извлекает сущности из текста используя Vertex AI Gemini
    
    Args:
        text_content: Текст для анализа
        max_length: Максимальная длина текста (Gemini лимит)
    
    Returns:
        dict: Словарь с найденными сущностями
    """
    
    # Ограничиваем размер текста
    if len(text_content) > max_length:
        text_content = text_content[:max_length]
    
    # Инициализация Vertex AI
    vertexai.init(project=PROJECT_ID, location=LOCATION)
    
    # Пробуем разные версии моделей (от новой к старой)
    models_to_try = [
        "gemini-2.0-flash-001",
        "gemini-1.5-flash",
        "gemini-1.5-pro-001",
    ]
    
    model = None
    model_used = None
    
    # Пытаемся инициализировать одну из доступных моделей
    for model_name in models_to_try:
        try:
            model = GenerativeModel(model_name)
            model_used = model_name
            break
        except Exception as e:
            continue
    
    if not model:
        return {'status': 'error', 'error': 'No models available'}
    
    # Промпт для извлечения сущностей
    prompt = f"""Ты — профессиональный аналитик данных. Твоя задача — извлечь из текста именованные сущности.

Текст:
{text_content}

Верни результат строго в формате JSON (массив объектов), без лишних слов и комментариев.
Для каждой уникальной сущности укажи:
- "name": название сущности (привести к нормализованной форме)
- "type": тип (PERSON, ORGANIZATION, LOCATION, EVENT, PRODUCT, CONCEPT)
- "count": количество упоминаний в тексте
- "sentiment": общая тональность упоминаний (positive, neutral, negative)

Примеры:
[
  {{"name": "Москва", "type": "LOCATION", "count": 3, "sentiment": "neutral"}},
  {{"name": "SpaceX", "type": "ORGANIZATION", "count": 2, "sentiment": "positive"}}
]

Только JSON, без текста до и после."""
    
    # Настройка для JSON ответа
    generation_config = GenerationConfig(
        response_mime_type="application/json",
        temperature=0.1,
        max_output_tokens=4096
    )
    
    try:
        response = model.generate_content(
            prompt,
            generation_config=generation_config
        )
        
        # Парсим JSON ответ
        entities = json.loads(response.text)
        
        return {
            'status': 'success',
            'entities': entities,
            'count': len(entities),
            'model': model_used
        }
        
    except json.JSONDecodeError as e:
        return {'status': 'error', 'error': f'JSON decode error: {str(e)}'}
    except Exception as e:
        return {'status': 'error', 'error': f'Generation error: {str(e)}'}


def analyze_all_parsed_texts():
    """Анализирует все спарсенные текстовые файлы"""
    
    print("=" * 80)
    print("🤖 АНАЛИЗ СУЩНОСТЕЙ ЧЕРЕЗ VERTEX AI (Gemini)")
    print("=" * 80)
    
    parsed_dir = 'parsed_texts_clean'
    
    if not os.path.exists(parsed_dir):
        print(f"❌ Папка {parsed_dir} не найдена")
        return False
    
    files = sorted(os.listdir(parsed_dir))
    
    if not files:
        print(f"❌ Нет файлов в {parsed_dir}")
        return False
    
    print(f"\n📁 Найдено файлов: {len(files)}\n")
    
    all_results = {
        'files_processed': 0,
        'files_successful': 0,
        'all_entities': {},
        'results': []
    }
    
    for i, filename in enumerate(files, 1):
        filepath = os.path.join(parsed_dir, filename)
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                text_content = f.read()
            
            print(f"[{i}/{len(files)}] {filename[:50]:<50}", end=' ', flush=True)
            
            result = extract_entities_from_text(text_content)
            
            if result and result.get('status') == 'success':
                print(f"✅ {result['count']} сущностей (модель: {result.get('model', 'unknown')})")
                
                # Агрегируем сущности
                for entity in result.get('entities', []):
                    entity_key = entity.get('name', '').lower()
                    if entity_key:
                        if entity_key not in all_results['all_entities']:
                            all_results['all_entities'][entity_key] = {
                                'name': entity.get('name', ''),
                                'type': entity.get('type', 'OTHER'),
                                'total_count': 0,
                                'sentiments': [],
                                'files': []
                            }
                        
                        all_results['all_entities'][entity_key]['total_count'] += entity.get('count', 1)
                        all_results['all_entities'][entity_key]['sentiments'].append(entity.get('sentiment', 'neutral'))
                        all_results['all_entities'][entity_key]['files'].append(filename)
                
                all_results['files_successful'] += 1
            else:
                print(f"⚠️  Ошибка: {result.get('error', 'Unknown')}")
            
            all_results['files_processed'] += 1
            
        except Exception as e:
            print(f"❌ {str(e)[:50]}")
            all_results['files_processed'] += 1
    
    # Сохраняем результаты
    output_file = 'vertex_ai_entities.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)
    
    print("\n" + "=" * 80)
    print(f"📊 РЕЗУЛЬТАТЫ:")
    print("=" * 80)
    print(f"✅ Успешно: {all_results['files_successful']}/{all_results['files_processed']}")
    print(f"🏷️  Найдено уникальных сущностей: {len(all_results['all_entities'])}")
    
    # Показываем ВСЕ сущности (или ТОП-50 если очень много)
    if all_results['all_entities']:
        all_entities_sorted = sorted(
            all_results['all_entities'].items(),
            key=lambda x: x[1]['total_count'],
            reverse=True
        )
        
        # Если более 50 сущностей, показываем все с разбором на группы
        if len(all_entities_sorted) > 50:
            print(f"\n🏆 ВСЕ {len(all_entities_sorted)} НАЙДЕННЫЕ СУЩНОСТИ (ТОП-50 + остальные):\n")
            
            # ТОП-50
            print("═" * 100)
            print("ТОП-50 ОСНОВНЫХ:")
            print("═" * 100)
            for i, (key, entity) in enumerate(all_entities_sorted[:50], 1):
                avg_sentiment = entity['sentiments'][0] if entity['sentiments'] else 'neutral'
                print(f"  {i:3}. {entity['name']:<35} | {entity['type']:<15} | {entity['total_count']:>4}x | {avg_sentiment:<8} | Источники: {len(entity['files'])}")
            
            # Остальные
            print("\n" + "═" * 100)
            print(f"ОСТАЛЬНЫЕ {len(all_entities_sorted) - 50} СУЩНОСТЕЙ:")
            print("═" * 100)
            for i, (key, entity) in enumerate(all_entities_sorted[50:], 51):
                avg_sentiment = entity['sentiments'][0] if entity['sentiments'] else 'neutral'
                print(f"  {i:3}. {entity['name']:<35} | {entity['type']:<15} | {entity['total_count']:>4}x | {avg_sentiment:<8} | Источники: {len(entity['files'])}")
        else:
            print(f"\n🏆 ВСЕ {len(all_entities_sorted)} НАЙДЕННЫЕ СУЩНОСТИ:")
            print()
            for i, (key, entity) in enumerate(all_entities_sorted, 1):
                avg_sentiment = entity['sentiments'][0] if entity['sentiments'] else 'neutral'
                print(f"  {i:3}. {entity['name']:<35} | {entity['type']:<15} | {entity['total_count']:>4}x | {avg_sentiment:<8} | Источники: {len(entity['files'])}")
    
    print(f"\n💾 РЕЗУЛЬТАТЫ СОХРАНЕНЫ: {output_file}")
    print("=" * 80)
    
    return True


if __name__ == '__main__':
    success = analyze_all_parsed_texts()
    exit(0 if success else 1)
