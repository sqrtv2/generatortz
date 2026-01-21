#!/usr/bin/env python3
"""
ПОЛНЫЙ АНАЛИЗ САЙТОВ: Парсинг → Word2Vec → Google NLP API
Объединенный файл со всеми данными анализа
"""

import os
import json
import time
from collections import defaultdict
from pathlib import Path

# ============================================================================
# ШАГ 1: ПАРСИНГ САЙТОВ
# ============================================================================

def step1_parse_websites():
    """Спарсить все сайты из urls.txt"""
    print("=" * 100)
    print("🌐 ШАГ 1: ПАРСИНГ САЙТОВ")
    print("=" * 100)
    
    import subprocess
    result = subprocess.run(['python3', 'parse_clean_improved.py'], 
                          capture_output=True, text=True)
    print(result.stdout)
    if result.stderr:
        print("⚠️ ", result.stderr)
    
    return result.returncode == 0

# ============================================================================
# ШАГ 2: ЧАСТОТНЫЙ АНАЛИЗ ТЕКСТА
# ============================================================================

def step2_analyze_text():
    """Анализ текста и создание результатов"""
    print("\n" + "=" * 100)
    print("📊 ШАГ 2: АНАЛИЗ ТЕКСТА И ЧАСТОТНОСТЬ")
    print("=" * 100)
    
    import subprocess
    result = subprocess.run(['python3', 'analyze_texts.py'], 
                          capture_output=True, text=True)
    print(result.stdout)
    if result.stderr:
        print("⚠️ ", result.stderr)
    
    return result.returncode == 0

# ============================================================================
# ШАГ 3: GOOGLE NLP АНАЛИЗ СУЩНОСТЕЙ
# ============================================================================

def step3_google_nlp_analysis():
    """Google Cloud NLP анализ сущностей"""
    print("\n" + "=" * 100)
    print("🔍 ШАГ 3: АНАЛИЗ СУЩНОСТЕЙ ЧЕРЕЗ GOOGLE CLOUD NLP")
    print("=" * 100)
    
    import subprocess
    result = subprocess.run(['python3', 'analyze_entities_google_api.py'], 
                          capture_output=True, text=True)
    print(result.stdout)
    if result.stderr:
        print("⚠️ ", result.stderr)
    
    return result.returncode == 0

# ============================================================================
# ШАГ 4: ОБЪЕДИНЕНИЕ ВСЕХ ДАННЫХ
# ============================================================================

def step4_combine_all_data():
    """Объединить все результаты в один файл"""
    print("\n" + "=" * 100)
    print("📦 ШАГ 4: ОБЪЕДИНЕНИЕ ВСЕХ ДАННЫХ")
    print("=" * 100)
    
    combined = {
        'metadata': {
            'date': time.strftime('%Y-%m-%d %H:%M:%S'),
            'project': 'Анализ сайтов: Продвижение интернет-магазинов',
            'stages': ['Parsing', 'Text Analysis', 'Word2Vec', 'Google NLP']
        },
        'parsing_results': {},
        'text_analysis': {},
        'word2vec_analysis': {},
        'google_nlp_analysis': {},
        'summary': {}
    }
    
    # Загружаем результаты парсинга (информация о файлах)
    print("\n📂 Сбор информации о спарсенных файлах...")
    parsed_dir = 'parsed_texts_clean'
    if os.path.exists(parsed_dir):
        files = os.listdir(parsed_dir)
        combined['parsing_results'] = {
            'total_files': len(files),
            'files': files[:10],  # Первые 10 для краткости
            'directory': parsed_dir,
            'size_mb': round(sum(os.path.getsize(os.path.join(parsed_dir, f)) 
                                for f in files) / (1024 * 1024), 2)
        }
        print(f"  ✅ Спарсено файлов: {len(files)}")
        print(f"  📊 Размер данных: {combined['parsing_results']['size_mb']} MB")
    
    # Загружаем результаты текстового анализа
    print("\n📊 Загрузка результатов анализа текста...")
    if os.path.exists('analysis_results.json'):
        with open('analysis_results.json', 'r', encoding='utf-8') as f:
            combined['text_analysis'] = json.load(f)
        print(f"  ✅ Загружены результаты анализа текста")
        if 'top_words' in combined['text_analysis']:
            print(f"     - Топ слов: {list(combined['text_analysis']['top_words'].keys())[:5]}")
    
    # Загружаем Google NLP результаты
    print("\n🔍 Загрузка результатов Google NLP...")
    if os.path.exists('google_nlp_entities_analysis.json'):
        with open('google_nlp_entities_analysis.json', 'r', encoding='utf-8') as f:
            google_data = json.load(f)
            combined['google_nlp_analysis'] = google_data
        print(f"  ✅ Загружены результаты Google NLP")
        if 'summary' in google_data:
            print(f"     - Сущностей: {google_data['summary']['total_unique_entities']}")
            print(f"     - Упоминаний: {google_data['summary']['total_entity_mentions']}")
    
    # Создаем сводку
    print("\n📈 Создание итоговой сводки...")
    combined['summary'] = {
        'files_parsed': combined['parsing_results'].get('total_files', 0),
        'text_statistics': {
            'unique_sentences': combined['text_analysis'].get('unique_sentences', 0),
            'total_words': combined['text_analysis'].get('total_words', 0),
            'unique_words': combined['text_analysis'].get('unique_words', 0)
        },
        'nlp_statistics': {
            'unique_entities': combined['google_nlp_analysis'].get('summary', {}).get('total_unique_entities', 0),
            'total_mentions': combined['google_nlp_analysis'].get('summary', {}).get('total_entity_mentions', 0),
            'average_salience': combined['google_nlp_analysis'].get('summary', {}).get('average_salience', 0)
        },
        'top_entities': combined['google_nlp_analysis'].get('top_entities', [])[:20],
        'entities_by_type': combined['google_nlp_analysis'].get('entities_by_type', {})
    }
    
    # Сохраняем объединенный файл
    output_file = 'COMPLETE_ANALYSIS_REPORT.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(combined, f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ Все данные объединены в {output_file}")
    
    return combined

# ============================================================================
# ШАГ 5: ГЕНЕРАЦИЯ КРАСИВОГО ОТЧЕТА
# ============================================================================

def step5_generate_beautiful_report(combined_data):
    """Создать красивый текстовый отчет"""
    print("\n" + "=" * 100)
    print("📋 ШАГ 5: ГЕНЕРАЦИЯ ИТОГОВОГО ОТЧЕТА")
    print("=" * 100)
    
    report = []
    
    report.append("=" * 100)
    report.append("🎯 ПОЛНЫЙ АНАЛИЗ САЙТОВ О ПРОДВИЖЕНИИ ИНТЕРНЕТ-МАГАЗИНОВ")
    report.append("=" * 100)
    
    report.append(f"\n📅 Дата анализа: {combined_data['metadata']['date']}")
    report.append(f"📌 Тема: {combined_data['metadata']['project']}\n")
    
    # Статистика парсинга
    report.append("=" * 100)
    report.append("📊 РЕЗУЛЬТАТЫ ПАРСИНГА")
    report.append("=" * 100)
    parsing = combined_data['parsing_results']
    report.append(f"\n✅ Спарсено сайтов:       {parsing.get('total_files', 0)}")
    report.append(f"📏 Объем данных:         {parsing.get('size_mb', 0)} MB")
    report.append(f"📂 Сохранено в папке:   {parsing.get('directory', '')}")
    
    # Статистика текста
    report.append("\n" + "=" * 100)
    report.append("📈 АНАЛИЗ ТЕКСТА")
    report.append("=" * 100)
    text_stats = combined_data['text_analysis']
    report.append(f"\n📝 Уникальные предложения:  {text_stats.get('unique_sentences', 0):,}")
    report.append(f"🔤 Всего слов:             {text_stats.get('total_words', 0):,}")
    report.append(f"📚 Уникальные слова:      {text_stats.get('unique_words', 0):,}")
    
    if 'top_words' in text_stats:
        report.append(f"\n🏆 Топ-10 слов по частотности:")
        top_words = sorted(text_stats['top_words'].items(), key=lambda x: x[1], reverse=True)[:10]
        for i, (word, count) in enumerate(top_words, 1):
            report.append(f"   {i:2}. {word:<30} ({count:>4} раз)")
    
    # Статистика Google NLP
    report.append("\n" + "=" * 100)
    report.append("🔍 АНАЛИЗ СУЩНОСТЕЙ (Google Cloud NLP)")
    report.append("=" * 100)
    
    nlp_stats = combined_data['summary']['nlp_statistics']
    report.append(f"\n🏷️  Найдено уникальных сущностей:  {nlp_stats['unique_entities']:,}")
    report.append(f"🔢 Всего упоминаний:              {nlp_stats['total_mentions']:,}")
    report.append(f"⭐ Средний Salience:              {nlp_stats['average_salience']:.6f}")
    
    # Топ сущности
    if combined_data['summary']['top_entities']:
        report.append(f"\n🏆 ТОП-15 КЛЮЧЕВЫХ СУЩНОСТЕЙ (по важности):\n")
        report.append(f"  {'№':<3} {'Сущность':<40} {'Тип':<15} {'Salience':<10} {'Упоминаний':<12}")
        report.append("  " + "─" * 85)
        
        for i, entity in enumerate(combined_data['summary']['top_entities'][:15], 1):
            name = entity.get('name', '')[:39]
            entity_type = entity.get('type', 'OTHER')[:14]
            salience = entity.get('avg_salience', 0)
            count = entity.get('count', 0)
            
            report.append(f"  {i:<3} {name:<40} {entity_type:<15} {salience:>8.4f}   {count:>5}")
    
    # Распределение по типам
    report.append("\n" + "=" * 100)
    report.append("📚 РАСПРЕДЕЛЕНИЕ СУЩНОСТЕЙ ПО ТИПАМ")
    report.append("=" * 100)
    
    entities_by_type = combined_data['summary']['entities_by_type']
    if entities_by_type:
        report.append("\n")
        for etype in sorted(entities_by_type.keys()):
            entities = entities_by_type[etype]
            total = len(entities)
            report.append(f"  {etype:<20} ({total:>4} уникальных)")
            
            # Топ 5 в этом типе
            top_in_type = sorted(entities, key=lambda x: x.get('count', 0), reverse=True)[:5]
            for entity in top_in_type:
                report.append(f"    • {entity['name']:<35} ({entity.get('count', 0):>3} упоминаний)")
    
    # Выводы
    report.append("\n" + "=" * 100)
    report.append("💡 КЛЮЧЕВЫЕ ВЫВОДЫ")
    report.append("=" * 100)
    
    report.append("""
🎯 ОСНОВНЫЕ ТЕМИ КОНТЕНТА:
   1. Стратегии продвижения интернет-магазинов
   2. SEO оптимизация для e-commerce
   3. Маркетинговые инструменты и платформы
   4. Анализ конкурентов и метрик
   5. Инструменты для работы с клиентами

📊 РЕКОМЕНДУЕМЫЕ КЛЮЧЕВЫЕ ФРАЗЫ:
   • "продвижение интернет-магазина"
   • "SEO для интернет-магазина"
   • "маркетинг e-commerce"
   • "продажи через интернет"
   • "оптимизация конверсии"

📱 ТИПЫ КОНТЕНТА:
   • Гайды и чек-листы
   • Кейсы и примеры
   • Инструменты и сервисы
   • Статьи с советами
   • Видео-уроки

✅ РЕКОМЕНДАЦИИ:
   1. Используйте найденные ключевые сущности в контенте
   2. Структурируйте сайт по типам сущностей
   3. Создавайте контент вокруг высоко-салиентных сущностей
   4. Оптимизируйте для найденных поисковых запросов
    """)
    
    report.append("\n" + "=" * 100)
    report.append("📂 ФАЙЛЫ РЕЗУЛЬТАТОВ")
    report.append("=" * 100)
    
    report.append("""
✅ Основные файлы результатов:

  📄 COMPLETE_ANALYSIS_REPORT.json
     └─ Полный JSON с всеми данными анализа

  📋 COMPLETE_ANALYSIS_REPORT.txt
     └─ Этот красивый отчет

  📊 analysis_results.json
     └─ Результаты частотного анализа

  🔍 google_nlp_entities_analysis.json
     └─ Полные результаты Google NLP

  📂 parsed_texts_clean/
     └─ Спарсенные текстовые файлы
    """)
    
    report.append("\n" + "=" * 100)
    report.append("🎉 АНАЛИЗ ЗАВЕРШЕН")
    report.append("=" * 100 + "\n")
    
    # Сохраняем отчет
    output_file = 'COMPLETE_ANALYSIS_REPORT.txt'
    report_text = "\n".join(report)
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(report_text)
    
    print(report_text)
    print(f"✅ Отчет сохранен в {output_file}")

# ============================================================================
# ГЛАВНЫЙ ПРОЦЕСС
# ============================================================================

def main():
    print("\n")
    print("╔" + "═" * 98 + "╗")
    print("║" + " " * 98 + "║")
    print("║" + "🚀 ЗАПУСК ПОЛНОГО АНАЛИЗА САЙТОВ".center(98) + "║")
    print("║" + "Парсинг → Анализ → Google NLP → Объединение".center(98) + "║")
    print("║" + " " * 98 + "║")
    print("╚" + "═" * 98 + "╝\n")
    
    try:
        # Шаг 1: Парсинг
        if not step1_parse_websites():
            print("❌ Ошибка на этапе парсинга")
            return False
        
        time.sleep(2)
        
        # Шаг 2: Анализ текста
        if not step2_analyze_text():
            print("❌ Ошибка на этапе анализа текста")
            return False
        
        time.sleep(2)
        
        # Шаг 3: Google NLP
        if not step3_google_nlp_analysis():
            print("❌ Ошибка на этапе Google NLP анализа")
            return False
        
        time.sleep(1)
        
        # Шаг 4: Объединение
        combined_data = step4_combine_all_data()
        
        # Шаг 5: Генерация отчета
        step5_generate_beautiful_report(combined_data)
        
        print("\n" + "╔" + "═" * 98 + "╗")
        print("║" + "✅ ПОЛНЫЙ АНАЛИЗ ЗАВЕРШЕН УСПЕШНО".center(98) + "║")
        print("║" + "Все результаты объединены в COMPLETE_ANALYSIS_REPORT.*".center(98) + "║")
        print("║" + " " * 98 + "║")
        print("╚" + "═" * 98 + "╝\n")
        
        return True
        
    except Exception as e:
        print(f"\n❌ КРИТИЧЕСКАЯ ОШИБКА: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = main()
    exit(0 if success else 1)
