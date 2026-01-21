#!/usr/bin/env python3
"""
Генерирует комбинированный отчет, объединяя результаты:
1. Google Cloud Natural Language API
2. Google Vertex AI (Gemini 2.0 Flash)
"""

import json
from datetime import datetime

def generate_combined_report():
    """Создает комбинированный отчет из двух источников"""
    
    print("=" * 80)
    print("📊 ГЕНЕРАЦИЯ КОМБИНИРОВАННОГО ОТЧЕТА")
    print("=" * 80)
    
    # Загружаем результаты Google NLP
    print("\n📖 Загружаю результаты Google Cloud NLP...")
    try:
        with open('google_nlp_entities_analysis.json', 'r', encoding='utf-8') as f:
            google_nlp_data = json.load(f)
    except FileNotFoundError:
        print("❌ Файл google_nlp_entities_analysis.json не найден")
        return False
    
    # Загружаем результаты Vertex AI
    print("📖 Загружаю результаты Google Vertex AI...")
    try:
        with open('vertex_ai_entities.json', 'r', encoding='utf-8') as f:
            vertex_ai_data = json.load(f)
    except FileNotFoundError:
        print("❌ Файл vertex_ai_entities.json не найден")
        return False
    
    # Извлекаем сущности из Google NLP (список -> набор имен)
    google_top_entities = google_nlp_data.get('top_entities', [])
    google_entity_names = set(e.get('name', '').lower() for e in google_top_entities if e.get('name'))
    
    # Извлекаем сущности из Vertex AI
    vertex_all_entities = vertex_ai_data.get('all_entities', {})
    vertex_entity_names = set(vertex_all_entities.keys())
    
    # Анализируем пересечения и отличия
    common_entities = google_entity_names & vertex_entity_names
    google_only = google_entity_names - vertex_entity_names
    vertex_only = vertex_entity_names - google_entity_names
    
    print(f"\n📊 АНАЛИЗ РЕЗУЛЬТАТОВ:")
    print(f"  Google NLP найдено: {len(google_entity_names)} уникальных имен")
    print(f"  Vertex AI найдено: {len(vertex_entity_names)} уникальных имен")
    print(f"  ✅ Обе системы подтвердили: {len(common_entities)} сущностей")
    print(f"  ❍ Только Google NLP: {len(google_only)} сущностей")
    print(f"  ❍ Только Vertex AI: {len(vertex_only)} сущностей")
    
    # Генерируем отчет
    report = []
    report.append("=" * 80)
    report.append("🔬 КОМБИНИРОВАННЫЙ АНАЛИЗ СУЩНОСТЕЙ")
    report.append("Google Cloud Natural Language API + Google Vertex AI (Gemini 2.0 Flash)")
    report.append("=" * 80)
    report.append("")
    report.append(f"📅 Дата анализа: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}")
    report.append("")
    
    # СТАТИСТИКА
    report.append("=" * 80)
    report.append("📊 СТАТИСТИКА")
    report.append("=" * 80)
    report.append("")
    report.append(f"Файлов обработано:")
    report.append(f"  • Google Cloud NLP: {google_nlp_data.get('summary', {}).get('successfully_processed', 0)}")
    report.append(f"  • Google Vertex AI: {vertex_ai_data.get('files_processed', 0)}")
    report.append("")
    report.append(f"Найдено сущностей:")
    report.append(f"  • Google Cloud NLP: {len(google_entity_names)} уникальных имен (в ТОП)")
    report.append(f"  • Google Cloud NLP (всего): {google_nlp_data.get('summary', {}).get('total_unique_entities', 0)} уникальных сущностей")
    report.append(f"  • Google Vertex AI: {len(vertex_entity_names)} уникальных")
    report.append(f"  • ✅ Общие (подтвержденные): {len(common_entities)}")
    report.append(f"  • ❍ Только Google NLP: {len(google_only)}")
    report.append(f"  • ❍ Только Vertex AI: {len(vertex_only)}")
    report.append("")
    
    # ТОП-20 ПОДТВЕРЕЖДЕННЫХ СУЩНОСТЕЙ
    report.append("=" * 80)
    report.append("🏆 ТОП-20 СУЩНОСТЕЙ (ПОДТВЕРЖДЕНЫ ОБЕИМИ СИСТЕМАМИ)")
    report.append("=" * 80)
    report.append("")
    
    confirmed_entities = {}
    for entity_name in common_entities:
        # Ищем в Google NLP
        google_info = None
        for g_entity in google_top_entities:
            if g_entity.get('name', '').lower() == entity_name:
                google_info = g_entity
                break
        
        # Ищем в Vertex AI
        vertex_info = vertex_all_entities.get(entity_name, {})
        
        if google_info:
            confirmed_entities[entity_name] = {
                'name': google_info.get('name', entity_name),
                'google_count': google_info.get('count', 0),
                'google_type': google_info.get('type', ''),
                'google_salience': google_info.get('avg_salience', 0),
                'vertex_count': vertex_info.get('total_count', 0),
                'vertex_type': vertex_info.get('type', ''),
                'vertex_sentiment': vertex_info.get('sentiments', ['neutral'])[0] if vertex_info.get('sentiments') else 'neutral',
                'combined_count': google_info.get('count', 0) + vertex_info.get('total_count', 0),
            }
    
    top_confirmed = sorted(
        confirmed_entities.items(),
        key=lambda x: x[1]['combined_count'],
        reverse=True
    )[:20]
    
    for i, (key, entity) in enumerate(top_confirmed, 1):
        report.append(f"{i:2}. {entity['name']:<35}")
        report.append(f"     Google NLP: {entity['google_count']:>3}x ({entity['google_type']:<15})")
        report.append(f"     Vertex AI: {entity['vertex_count']:>3}x ({entity['vertex_type']:<15}) | Тональность: {entity['vertex_sentiment']}")
        report.append(f"     💪 Общее упоминаний: {entity['combined_count']}x (Salience: {entity['google_salience']:.4f})")
        report.append("")
    
    # ТОП-10 СУЩНОСТЕЙ ТОЛЬКО GOOGLE NLP
    report.append("=" * 80)
    report.append("🔹 ТОП-10 СУЩНОСТЕЙ ТОЛЬКО GOOGLE CLOUD NLP")
    report.append("=" * 80)
    report.append("")
    
    google_unique_entities = []
    for g_entity in google_top_entities:
        if g_entity.get('name', '').lower() in google_only:
            google_unique_entities.append({
                'name': g_entity.get('name', ''),
                'count': g_entity.get('count', 0),
                'type': g_entity.get('type', ''),
                'salience': g_entity.get('avg_salience', 0),
            })
    
    google_unique_entities = sorted(google_unique_entities, key=lambda x: x['count'], reverse=True)[:10]
    
    for i, entity in enumerate(google_unique_entities, 1):
        report.append(f"{i:2}. {entity['name']:<40} | {entity['count']:>3}x | {entity['type']:<15} | Sal: {entity['salience']:.4f}")
    report.append("")
    
    # ТОП-10 СУЩНОСТЕЙ ТОЛЬКО VERTEX AI
    report.append("=" * 80)
    report.append("🔹 ТОП-10 СУЩНОСТЕЙ ТОЛЬКО GOOGLE VERTEX AI")
    report.append("=" * 80)
    report.append("")
    
    vertex_unique_entities = []
    for entity_key, entity_data in vertex_all_entities.items():
        if entity_key in vertex_only:
            vertex_unique_entities.append({
                'name': entity_data.get('name', entity_key),
                'count': entity_data.get('total_count', 0),
                'type': entity_data.get('type', ''),
                'sentiment': entity_data.get('sentiments', ['neutral'])[0] if entity_data.get('sentiments') else 'neutral',
            })
    
    vertex_unique_entities = sorted(vertex_unique_entities, key=lambda x: x['count'], reverse=True)[:10]
    
    for i, entity in enumerate(vertex_unique_entities, 1):
        report.append(f"{i:2}. {entity['name']:<40} | {entity['count']:>3}x | {entity['type']:<15} | {entity['sentiment']}")
    report.append("")
    
    # ЗАКЛЮЧЕНИЕ
    report.append("=" * 80)
    report.append("💡 ВЫВОДЫ И РЕКОМЕНДАЦИИ")
    report.append("=" * 80)
    report.append("")
    
    total_unique = len(google_entity_names) + len(vertex_entity_names) - len(common_entities)
    confidence_score = (len(common_entities) / total_unique * 100) if total_unique > 0 else 0
    
    report.append(f"✅ Уровень подтверждения сущностей: {confidence_score:.1f}%")
    report.append("")
    report.append(f"• Обе системы подтвердили: {len(common_entities)} сущностей")
    report.append(f"  (высокая надежность результатов)")
    report.append("")
    report.append(f"• Google Cloud NLP добавил: {len(google_only)} уникальных сущностей в ТОП")
    report.append(f"  (специализирован на грамматическом анализе и выделении сущностей)")
    report.append("")
    report.append(f"• Vertex AI (Gemini 2.0) добавил: {len(vertex_only)} уникальных сущностей")
    report.append(f"  (превосходит в понимании контекста и анализе тональности)")
    report.append("")
    report.append(f"• Общий пул уникальных сущностей: {total_unique}")
    report.append("")
    
    # Сохраняем отчет
    output_file = 'COMBINED_ANALYSIS_REPORT.txt'
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(report))
    
    print(f"\n✅ Отчет сохранен: {output_file}")
    print("=" * 80)
    
    return True


if __name__ == '__main__':
    success = generate_combined_report()
    exit(0 if success else 1)
