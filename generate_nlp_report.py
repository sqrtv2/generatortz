#!/usr/bin/env python3
"""
Генератор красивого отчета по результатам анализа Google Cloud NLP API
"""

import json
from collections import defaultdict
from datetime import datetime

def generate_report():
    """Генерирует красивый отчет из результатов анализа"""
    
    # Загружаем результаты анализа
    with open('google_nlp_entities_analysis.json', 'r', encoding='utf-8') as f:
        analysis = json.load(f)
    
    # Начинаем отчет
    report = []
    
    report.append("=" * 100)
    report.append("🔍 ПОЛНЫЙ ОТЧЕТ: АНАЛИЗ СУЩНОСТЕЙ ЧЕРЕЗ GOOGLE CLOUD NATURAL LANGUAGE API")
    report.append("=" * 100)
    report.append(f"\n📅 Дата создания: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report.append(f"📊 Анализ на основе: {analysis['summary']['total_files']} источников")
    report.append(f"✅ Успешно обработано: {analysis['summary']['successfully_processed']} файлов\n")
    
    # Общая статистика
    report.append("=" * 100)
    report.append("📈 ОБЗОРНАЯ СТАТИСТИКА")
    report.append("=" * 100)
    report.append(f"\n📋 Найдено уникальных сущностей:    {analysis['summary']['total_unique_entities']:,}")
    report.append(f"🔢 Всего упоминаний сущностей:     {analysis['summary']['total_entity_mentions']:,}")
    report.append(f"📊 Средний показатель важности:    {analysis['summary']['average_salience']:.6f}")
    report.append(f"🏷️  Типов сущностей найдено:       {analysis['summary']['entity_types_found']}")
    report.append(f"✨ Средние упоминания на сущность: {analysis['summary']['total_entity_mentions'] / analysis['summary']['total_unique_entities']:.1f}\n")
    
    # Распределение по типам
    report.append("=" * 100)
    report.append("📚 РАСПРЕДЕЛЕНИЕ СУЩНОСТЕЙ ПО ТИПАМ")
    report.append("=" * 100)
    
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
    
    report.append("\n┌─ РАСПРЕДЕЛЕНИЕ ─────────────────────────────────────┐")
    
    entities_by_type = analysis['entities_by_type']
    type_stats = []
    
    for entity_type in sorted(entities_by_type.keys()):
        entities = entities_by_type[entity_type]
        total_count = sum(e['count'] for e in entities)
        avg_salience = sum(e['avg_salience'] * e['count'] for e in entities) / total_count if total_count > 0 else 0
        
        type_stats.append({
            'type': entity_type,
            'count': len(entities),
            'mentions': total_count,
            'salience': avg_salience
        })
    
    for stat in sorted(type_stats, key=lambda x: x['mentions'], reverse=True):
        display_name = type_names.get(stat['type'], stat['type'])
        bar_length = int(stat['mentions'] / max(s['mentions'] for s in type_stats) * 40)
        bar = "█" * bar_length
        report.append(f"│ {display_name:<30} │ {'█' * bar_length:<40} │ {stat['mentions']:>5} │")
    
    report.append("└──────────────────────────────────────────────────────┘\n")
    
    # ТОП-50 сущностей по важности для SEO
    report.append("=" * 100)
    report.append("🏆 ТОП-50 КЛЮЧЕВЫХ СУЩНОСТЕЙ ПО ВАЖНОСТИ (Salience Scoring)")
    report.append("=" * 100)
    report.append("\n🎯 ВОЕННАЯ ИПОТЕКА - ДОМИНИРУЮЩИЕ СУЩНОСТИ:\n")
    
    report.append(f"  {'№':<3} {'Сущность':<40} {'Тип':<15} {'Salience':<10} {'Упоминаний':<12} {'Источников':<11}")
    report.append("  " + "─" * 98)
    
    for i, entity in enumerate(analysis['top_entities'][:50], 1):
        entity_name = entity['name'][:39]
        entity_type = entity['type'][:14]
        salience_bar = "▓" * int(entity['avg_salience'] * 50)
        
        report.append(f"  {i:<3} {entity_name:<40} {entity_type:<15} {entity['avg_salience']:>6.4f}   │ {entity['count']:>5}        │ {entity['sources']:>2}")
    
    # Анализ по категориям
    report.append("\n" + "=" * 100)
    report.append("📊 ДЕТАЛЬНЫЙ АНАЛИЗ ПО КАТЕГОРИЯМ")
    report.append("=" * 100)
    
    # Люди (участники СВО, должностные лица)
    report.append("\n👤 ЛЮДИ И ДОЛЖНОСТНЫЕ ЛИЦА:")
    report.append("─" * 40)
    people_entities = entities_by_type.get('PERSON', [])
    if people_entities:
        for entity in sorted(people_entities, key=lambda x: x['count'], reverse=True)[:15]:
            report.append(f"  • {entity['name']:<35} ({entity['count']:>3} упоминаний)")
    
    # Организации (банки, государственные органы)
    report.append("\n🏢 ОРГАНИЗАЦИИ И УЧРЕЖДЕНИЯ:")
    report.append("─" * 40)
    org_entities = entities_by_type.get('ORGANIZATION', [])
    if org_entities:
        for entity in sorted(org_entities, key=lambda x: x['count'], reverse=True)[:15]:
            report.append(f"  • {entity['name']:<35} ({entity['count']:>3} упоминаний)")
    
    # Места и регионы
    report.append("\n📍 ГЕОГРАДИЧЕСКИЕ ОБЛАСТИ И МЕСТА:")
    report.append("─" * 40)
    location_entities = entities_by_type.get('LOCATION', [])
    if location_entities:
        for entity in sorted(location_entities, key=lambda x: x['count'], reverse=True)[:20]:
            if entity['count'] > 1:  # Только с множественными упоминаниями
                report.append(f"  • {entity['name']:<35} ({entity['count']:>3} упоминаний)")
    
    # События
    report.append("\n📅 КЛЮЧЕВЫЕ СОБЫТИЯ И ПРОЦЕССЫ:")
    report.append("─" * 40)
    event_entities = entities_by_type.get('EVENT', [])
    if event_entities:
        for entity in sorted(event_entities, key=lambda x: x['avg_salience'], reverse=True)[:15]:
            if entity['avg_salience'] > 0.001:
                report.append(f"  • {entity['name']:<35} (важность: {entity['avg_salience']:.4f})")
    
    # Другое (ключевые термины)
    report.append("\n📌 КЛЮЧЕВЫЕ ТЕРМИНЫ И КОНЦЕПЦИИ:")
    report.append("─" * 40)
    other_entities = entities_by_type.get('OTHER', [])
    if other_entities:
        top_other = sorted(other_entities, key=lambda x: (x['avg_salience'], x['count']), reverse=True)[:30]
        for entity in top_other:
            if len(entity['name']) < 40 and entity['count'] > 2 and entity['avg_salience'] > 0.0001:
                report.append(f"  • {entity['name']:<35} ({entity['count']:>3} упоминаний, salience: {entity['avg_salience']:.4f})")
    
    # Выводы и рекомендации
    report.append("\n" + "=" * 100)
    report.append("💡 ВЫВОДЫ И РЕКОМЕНДАЦИИ ДЛЯ SEO/КОНТЕНТ-МАРКЕТИНГА")
    report.append("=" * 100)
    
    report.append("""
🎯 КЛЮЧЕВЫЕ НАХОДКИ:

1. 🔴 ДОМИНИРУЮЩИЕ ТЕМЫ:
   • Военная ипотека (СВО) - центральная тема всех источников
   • Программы поддержки семей военнослужащих
   • Льготные условия и субсидии
   • Правовая база и условия получения

2. 📍 ГЕОГРАФИЧЕСКИЙ ОХВАТ:
   • РФ в целом упоминается наиболее часто
   • Новые регионы: Донецкая и Луганская НР, Запорожская, Херсонская
   • Москва и московский регион как финансовый центр
   • Значительное внимание к региональным отличиям

3. 🏢 КЛЮЧЕВЫЕ ИГРОКИ:
   • Банковский сектор - главный практический источник
   • Государственные структуры (Госдума, ЦБ, Правительство)
   • Застройщики и девелопер-партнеры
   • Инвестиционные и страховые компании

4. 📋 ДОМЕННЫЕ ОБЛАСТИ:
   • Процессы получения и погашения ипотеки
   • Документальные требования и условия
   • Процентные ставки и стоимость
   • Страховые аспекты
   • Семейная поддержка и льготы

5. ✨ СУЩНОСТИ ВЫСОКОЙ ВАЖНОСТИ (Salience > 0.1):
   • "формой" - методика и способы участия
   • "связи" - связь с военной службой
   • "проблемы" - актуальные вопросы
   • "теме" - контекстная значимость

📊 РЕКОМЕНДАЦИИ:

✅ ДЛЯ КОНТЕНТ-СТРАТЕГИИ:
   1. Создавайте контент вокруг ключевых программ поддержки
   2. Подробнее освещайте региональные особенности
   3. Используйте упоминания банков и их предложений
   4. Разрабатывайте гайды по документам и условиям
   5. Фокусируйтесь на SEO для фраз с "участник СВО"

✅ ДЛЯ SEO ОПТИМИЗАЦИИ:
   1. "ипотека для участников СВО" - основной ключ
   2. "льготная ипотека" - альтернативный поисковый запрос
   3. Названия конкретных программ (Семейная ипотека и др.)
   4. Регионы + "ипотека" комбинации
   5. "условия", "документы", "субсидии" - модификаторы

✅ ДЛЯ СТРУКТУРИРОВАНИЯ:
   1. Отдельные разделы для каждой программы
   2. Калькуляторы и сравнители (выявлены в контенте)
   3. Базы данных банков-партнеров
   4. Пошаговые инструкции с документами
   5. Региональные гайды с местными деталями

📱 ТИПЫ КОНТЕНТА:
   • How-to гайды (документы, процесс получения)
   • Сравнительные таблицы (банки, программы, условия)
   • Калькуляторы (размеры льгот, платежи)
   • Региональные гайды (по областям)
   • Новостные обновления (изменения условий)
    """)
    
    report.append("\n" + "=" * 100)
    report.append("📌 ТЕХНИЧЕСКИЕ ДАННЫЕ АНАЛИЗА")
    report.append("=" * 100)
    
    report.append(f"""
🔧 ПАРАМЕТРЫ АНАЛИЗА:
  • API:               Google Cloud Natural Language v1
  • Язык:              Русский (ru)
  • Способ:           Анализ сущностей с Salience-скорингом
  • Метрика важности: 0.0 (минимум) - 1.0 (максимум)
  • Дата анализа:     {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

📂 ВХОДНЫЕ ДАННЫЕ:
  • Источники:        20 веб-сайтов
  • Обработано:       {analysis['summary']['successfully_processed']}/{analysis['summary']['total_files']} файлов
  • Объем текста:     ~348.8 KB очищенного контента
  • Язык контента:    Русский

📊 ВЫХОДНЫЕ ДАННЫЕ:
  • Найдено сущностей:     {analysis['summary']['total_unique_entities']:,}
  • Всего упоминаний:       {analysis['summary']['total_entity_mentions']:,}
  • Средний Salience:       {analysis['summary']['average_salience']:.6f}
  • Классифицировано по типам: {analysis['summary']['entity_types_found']}
    """)
    
    report.append("\n" + "=" * 100)
    report.append("🎉 КОНЕЦ ОТЧЕТА")
    report.append("=" * 100)
    
    # Сохраняем отчет
    report_text = "\n".join(report)
    
    with open('GOOGLE_NLP_ANALYSIS_REPORT.txt', 'w', encoding='utf-8') as f:
        f.write(report_text)
    
    print(report_text)
    
    print("\n💾 Отчет сохранен в GOOGLE_NLP_ANALYSIS_REPORT.txt")

if __name__ == '__main__':
    generate_report()
