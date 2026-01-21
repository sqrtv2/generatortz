#!/usr/bin/env python3
"""
Отчет по Google Cloud Natural Language API анализу
Анализ сущностей, типов, Salience скорінг
"""

import json
import os
from datetime import datetime
from collections import defaultdict
import re

def normalize_entity_name(name):
    """Нормализует имя сущности для объединения дублей"""
    # Преобразуем в нижний регистр
    normalized = name.lower().strip()
    # Удаляем лишние пробелы
    normalized = re.sub(r'\s+', ' ', normalized)
    return normalized

def is_valid_entity_name(name):
    """Проверяет, является ли сущность валидной (без ошибок кодировки)"""
    # Исключаем сущности с ошибками кодировки
    invalid_patterns = ['Ñ', 'Ð', 'ð', 'μ', '​', '\x00']
    for pattern in invalid_patterns:
        if pattern in name:
            return False
    
    # Исключаем пустые и слишком короткие
    if len(name.strip()) < 2:
        return False
    
    return True

def merge_duplicate_entities(entities_list):
    """Объединяет дублирующиеся сущности по нормализованному имени"""
    merged = {}
    
    for entity in entities_list:
        normalized_key = normalize_entity_name(entity.get('name', ''))
        
        if normalized_key not in merged:
            # Первое вхождение - используем оригинальное имя
            merged[normalized_key] = {
                'name': entity.get('name', ''),
                'type': entity.get('type', 'OTHER'),
                'count': entity.get('count', 0),
                'avg_salience': entity.get('avg_salience', 0),
                'sources': entity.get('sources', 0)
            }
        else:
            # Последующие - объединяем данные
            merged[normalized_key]['count'] += entity.get('count', 0)
            merged[normalized_key]['sources'] = max(merged[normalized_key]['sources'], entity.get('sources', 0))
            # Берём среднее салиенс
            old_salience = merged[normalized_key]['avg_salience']
            new_salience = entity.get('avg_salience', 0)
            merged[normalized_key]['avg_salience'] = (old_salience + new_salience) / 2
    
    # Возвращаем отсортированный список
    return sorted(merged.values(), key=lambda x: x['count'], reverse=True)

def generate_google_nlp_report():
    """Генерирует отчет по Google NLP анализу"""
    
    print("=" * 100)
    print("🔍 ГЕНЕРАЦИЯ ОТЧЕТА ПО GOOGLE CLOUD NLP АНАЛИЗУ")
    print("=" * 100)
    
    # Загружаем результаты анализа
    if not os.path.exists('google_nlp_entities_analysis.json'):
        print("❌ Файл google_nlp_entities_analysis.json не найден")
        return False
    
    with open('google_nlp_entities_analysis.json', 'r', encoding='utf-8') as f:
        nlp_data = json.load(f)
    
    # Фильтруем сущности - оставляем только валидные и встречающиеся на 3+ сайтах
    MIN_SOURCES = 3  # Минимум сайтов для включения в анализ
    
    if 'entities_by_type' in nlp_data:
        filtered_entities = {}
        for entity_type, entities in nlp_data['entities_by_type'].items():
            filtered_list = []
            for entity in entities:
                if is_valid_entity_name(entity.get('name', '')) and entity.get('sources', 0) >= MIN_SOURCES:
                    filtered_list.append(entity)
            if filtered_list:
                # Объединяем дублирующиеся сущности по типам
                merged = merge_duplicate_entities(filtered_list)
                filtered_entities[entity_type] = merged
        
        nlp_data['entities_by_type'] = filtered_entities
    
    if 'top_entities' in nlp_data:
        filtered_entities = [e for e in nlp_data['top_entities'] 
                           if is_valid_entity_name(e.get('name', '')) and e.get('sources', 0) >= MIN_SOURCES]
        # Объединяем дублирующиеся сущности (разные формы одного слова)
        nlp_data['top_entities'] = merge_duplicate_entities(filtered_entities)
    
    report = []
    
    # Заголовок
    report.append("=" * 100)
    report.append("🔍 ОТЧЕТ ПО GOOGLE CLOUD NATURAL LANGUAGE API")
    report.append("=" * 100)
    report.append(f"\n📅 Дата создания: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report.append(f"🔑 API: Google Cloud Natural Language v1")
    report.append(f"🌍 Язык: Русский (ru)")
    report.append("")
    
    # Общая статистика
    report.append("\n" + "=" * 100)
    report.append("📊 ОБЩАЯ СТАТИСТИКА")
    report.append("=" * 100)
    
    report.append(f"\n⚠️  ФИЛЬТРАЦИЯ: Включены только сущности, встречающиеся на 3+ сайтах")
    report.append(f"   (исключены: мусор кодировки и маловажные единичные упоминания)\n")
    
    summary = nlp_data.get('summary', {})
    report.append(f"✅ Успешно обработано файлов:     {summary.get('successfully_processed', 0)}/{summary.get('total_files', 0)}")
    report.append(f"🏷️  Найдено уникальных сущностей:  {summary.get('total_unique_entities', 0):,}")
    report.append(f"🔢 Всего упоминаний сущностей:    {summary.get('total_entity_mentions', 0):,}")
    report.append(f"⭐ Средний Salience (важность):   {summary.get('average_salience', 0):.6f}")
    report.append(f"🏷️  Типов сущностей найдено:     {summary.get('entity_types_found', 0)}")
    report.append(f"📊 Среднее упоминаний на сущность: {summary.get('total_entity_mentions', 0) / max(1, summary.get('total_unique_entities', 1)):.1f}")
    
    # Распределение по типам
    report.append("\n" + "=" * 100)
    report.append("📚 РАСПРЕДЕЛЕНИЕ ПО ТИПАМ СУЩНОСТЕЙ")
    report.append("=" * 100)
    
    entities_by_type = nlp_data.get('entities_by_type', {})
    
    type_names = {
        'UNKNOWN': '❓ НЕИЗВЕСТНЫЕ',
        'PERSON': '👤 ЛЮДИ',
        'LOCATION': '📍 МЕСТА',
        'ORGANIZATION': '🏢 ОРГАНИЗАЦИИ',
        'EVENT': '📅 СОБЫТИЯ',
        'WORK_OF_ART': '🎨 ПРОИЗВЕДЕНИЯ',
        'CONSUMER_GOOD': '📦 ТОВАРЫ',
        'OTHER': '📌 ПРОЧЕЕ',
        'NUMBER': '🔢 ЧИСЛА',
        'ADDRESS': '🏠 АДРЕСА',
        'DATE': '📆 ДАТЫ',
        'PHONE_NUMBER': '☎️  ТЕЛЕФОНЫ',
        'PRICE': '💰 ЦЕНЫ'
    }
    
    report.append("\n")
    
    # Создаем статистику по типам
    type_stats = []
    for entity_type in sorted(entities_by_type.keys()):
        entities = entities_by_type[entity_type]
        total_mentions = sum(e.get('count', 0) for e in entities)
        type_stats.append({
            'type': entity_type,
            'unique': len(entities),
            'mentions': total_mentions,
            'entities': entities
        })
    
    # Сортируем по количеству упоминаний
    type_stats.sort(key=lambda x: x['mentions'], reverse=True)
    
    max_mentions = max((t['mentions'] for t in type_stats), default=1)
    
    for stat in type_stats:
        display_name = type_names.get(stat['type'], stat['type'])
        bar_length = int((stat['mentions'] / max_mentions) * 40) if max_mentions > 0 else 0
        bar = "█" * bar_length
        percentage = (stat['mentions'] / summary.get('total_entity_mentions', 1)) * 100
        
        report.append(f"  {display_name:<25} {bar:<40} {stat['mentions']:>6} ({percentage:>5.1f}%) | {stat['unique']:>4} уникальных")
    
    # ТОП сущности по Salience
    report.append("\n" + "=" * 100)
    report.append("🏆 ТОП-50 СУЩНОСТЕЙ ПО ВАЖНОСТИ (Salience)")
    report.append("=" * 100)
    
    top_entities = nlp_data.get('top_entities', [])
    
    if top_entities:
        report.append(f"\n  {'№':<3} {'Сущность':<40} {'Тип':<15} {'Salience':<12} {'Упоминаний':<12} {'Источников':<12}")
        report.append("  " + "─" * 97)
        
        for i, entity in enumerate(top_entities[:50], 1):
            name = entity.get('name', '')[:39]
            entity_type = entity.get('type', 'OTHER')[:14]
            salience = entity.get('avg_salience', 0)
            count = entity.get('count', 0)
            sources = entity.get('sources', 0)
            
            salience_bar = "▓" * int(salience * 50)
            
            report.append(f"  {i:<3} {name:<40} {entity_type:<15} {salience:>8.4f}   {count:>8}      {sources:>2}")
    
    # Детальный анализ по категориям
    report.append("\n" + "=" * 100)
    report.append("🔍 ДЕТАЛЬНЫЙ АНАЛИЗ ПО КАТЕГОРИЯМ")
    report.append("=" * 100)
    
    # Люди
    if 'PERSON' in entities_by_type:
        report.append("\n👤 ЛЮДИ И ДОЛЖНОСТНЫЕ ЛИЦА:")
        report.append("─" * 60)
        people = sorted(entities_by_type['PERSON'], key=lambda x: x.get('count', 0), reverse=True)[:15]
        for i, entity in enumerate(people, 1):
            report.append(f"  {i:2}. {entity['name']:<40} ({entity.get('count', 0):>4} упоминаний)")
    
    # Организации
    if 'ORGANIZATION' in entities_by_type:
        report.append("\n🏢 ОРГАНИЗАЦИИ И УЧРЕЖДЕНИЯ:")
        report.append("─" * 60)
        orgs = sorted(entities_by_type['ORGANIZATION'], key=lambda x: x.get('count', 0), reverse=True)[:15]
        for i, entity in enumerate(orgs, 1):
            report.append(f"  {i:2}. {entity['name']:<40} ({entity.get('count', 0):>4} упоминаний)")
    
    # Места
    if 'LOCATION' in entities_by_type:
        report.append("\n📍 ГЕОГРАФИЧЕСКИЕ ОБЛАСТИ И МЕСТА:")
        report.append("─" * 60)
        locations = sorted(entities_by_type['LOCATION'], key=lambda x: x.get('count', 0), reverse=True)[:20]
        for i, entity in enumerate(locations, 1):
            if entity.get('count', 0) > 1:
                report.append(f"  {i:2}. {entity['name']:<40} ({entity.get('count', 0):>4} упоминаний)")
    
    # События
    if 'EVENT' in entities_by_type:
        report.append("\n📅 КЛЮЧЕВЫЕ СОБЫТИЯ И ПРОЦЕССЫ:")
        report.append("─" * 60)
        events = sorted(entities_by_type['EVENT'], key=lambda x: x.get('avg_salience', 0), reverse=True)[:15]
        for i, entity in enumerate(events, 1):
            if entity.get('avg_salience', 0) > 0.001:
                report.append(f"  {i:2}. {entity['name']:<35} (важность: {entity.get('avg_salience', 0):.4f})")
    
    # Анализ Salience скорінга
    report.append("\n" + "=" * 100)
    report.append("⭐ АНАЛИЗ SALIENCE (ВАЖНОСТЬ СУЩНОСТЕЙ)")
    report.append("=" * 100)
    
    report.append("""
🎯 ИНТЕРПРЕТАЦИЯ SALIENCE:

  > 0.5   ████████████████████████ Критически важные сущности
  0.1-0.5 ███████████ Очень важные сущности
  0.01-0.1 ██████ Важные сущности
  0.001-0.01 ███ Умеренно важные сущности
  < 0.001 █ Маловажные сущности

🔍 НАЙДЕННЫЕ СУЩНОСТИ С ВЫСОКИМ SALIENCE:
""")
    
    # Находим сущности с высоким Salience
    high_salience = [e for e in top_entities if e.get('avg_salience', 0) > 0.1]
    if high_salience:
        for i, entity in enumerate(high_salience[:10], 1):
            salience_level = "👑" if entity.get('avg_salience', 0) > 0.3 else "⭐" if entity.get('avg_salience', 0) > 0.1 else "✨"
            report.append(f"  {salience_level} {entity['name']:<40} ({entity.get('avg_salience', 0):.4f})")
    
    # Выводы
    report.append("\n" + "=" * 100)
    report.append("💡 ВЫВОДЫ ДЛЯ SEO/КОНТЕНТ-МАРКЕТИНГА")
    report.append("=" * 100)
    
    report.append("""
✅ КЛЮЧЕВЫЕ РЕКОМЕНДАЦИИ:

1. ИСПОЛЬЗОВАНИЕ СУЩНОСТЕЙ:
   • Высоко-Salience сущности (> 0.1) - основные для SEO оптимизации
   • Умеренно-важные (0.01-0.1) - вспомогательные ключи
   • Низкие значения - фоновая информация

2. СТРУКТУРИРОВАНИЕ КОНТЕНТА:
   • Группируйте контент по типам найденных сущностей
   • Создавайте отдельные разделы для PERSON, ORGANIZATION, LOCATION
   • Используйте структурированные данные (Schema.org) для сущностей

3. ВНУТРЕННЕЕ СВЯЗЫВАНИЕ:
   • Создавайте связи между упоминаемыми сущностями
   • Используйте якоры с названиями найденных сущностей
   • Структурируйте навигацию по типам сущностей

4. МЕТАДАННЫЕ И РАЗМЕТКА:
   • Используйте найденные сущности в мета-описаниях
   • Добавьте разметку для Named Entities
   • Используйте Knowledge Graph интеграцию

5. КОНТЕНТНАЯ СТРАТЕГИЯ:
   • Создавайте контент вокруг высоко-салиентных сущностей
   • Разрабатывайте связанный контент для связанных сущностей
   • Оптимизируйте для долгохвостовых запросов с сущностями
    """)
    
    # Методология
    report.append("\n" + "=" * 100)
    report.append("📋 МЕТОДОЛОГИЯ АНАЛИЗА")
    report.append("=" * 100)
    
    report.append("""
🔬 ИСПОЛЬЗОВАННЫЕ МЕТОДЫ:

1. GOOGLE CLOUD NLP API:
   • Автоматическое извлечение именованных сущностей (Named Entity Recognition)
   • Классификация по 12 типам (PERSON, ORG, LOCATION, EVENT и т.д.)
   • Вычисление Salience - метрики важности в контексте (0.0-1.0)
   • Связывание с Knowledge Graph для дополнительной информации

2. ТИПЫ СУЩНОСТЕЙ:
   • PERSON - люди, персоны, должностные лица
   • LOCATION - географические места, регионы, страны
   • ORGANIZATION - организации, компании, учреждения
   • EVENT - события, процессы, действия
   • CONSUMER_GOOD - товары, продукты, услуги
   • WORK_OF_ART - документы, законы, произведения
   • NUMBER - числовые значения, количества
   • DATE - даты, временные точки
   • PRICE - ценовые точки, стоимости
   • PHONE_NUMBER - контакты, номера телефонов
   • ADDRESS - адреса, места проживания
   • OTHER - прочие сущности

3. SALIENCE СКОРІНГ:
   • Вычисляется на основе частотности и контекстной важности
   • Показывает, насколько сущность центральна для документа
   • Значения от 0.0 (не важно) до 1.0 (критически важно)
   • Используется для выявления ключевых тем

4. МНОГОДОКУМЕНТНЫЙ АНАЛИЗ:
   • Агрегирование сущностей из нескольких файлов
   • Подсчет общего количества упоминаний
   • Вычисление среднего Salience
   • Выявление сущностей, встречающихся в разных источниках
    """)
    
    # Статистика обработки
    report.append("\n" + "=" * 100)
    report.append("📊 СТАТИСТИКА ОБРАБОТКИ")
    report.append("=" * 100)
    
    raw_results = nlp_data.get('raw_results', [])
    if raw_results:
        successful = sum(1 for r in raw_results if r.get('status') == 'success')
        report.append(f"\n✅ Успешная обработка:      {successful}/{len(raw_results)} файлов")
        
        if successful < len(raw_results):
            report.append(f"❌ Ошибок:                  {len(raw_results) - successful} файлов")
    
    # Заключение
    report.append("\n" + "=" * 100)
    report.append("🎯 ЗАКЛЮЧЕНИЕ")
    report.append("=" * 100)
    
    report.append(f"""
Google Cloud Natural Language API выявил {summary.get('total_unique_entities', 0):,} 
уникальных сущностей с {summary.get('total_entity_mentions', 0):,} общими упоминаниями 
в анализируемых текстах.

Найденные сущности четко отражают тематику контента и могут быть использованы для:
• SEO оптимизации и улучшения видимости в поиске
• Структурирования контента по темам
• Создания связанного контента
• Улучшения пользовательского опыта через понимание главных тем
• Развития Knowledge Graph представления сайта
    """)
    
    report.append("\n" + "=" * 100)
    report.append("✅ КОНЕЦ ОТЧЕТА ПО GOOGLE CLOUD NLP")
    report.append("=" * 100 + "\n")
    
    # Сохраняем отчет
    output_file = 'GOOGLE_NLP_REPORT.txt'
    report_text = "\n".join(report)
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(report_text)
    
    print(report_text)
    print(f"\n✅ Отчет сохранен в {output_file}")
    
    return True

if __name__ == '__main__':
    success = generate_google_nlp_report()
    exit(0 if success else 1)
