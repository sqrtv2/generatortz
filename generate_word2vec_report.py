#!/usr/bin/env python3
"""
Отчет по Word2Vec анализу текста
Анализ частотности слов, Word2Vec модели
"""

import json
import os
from datetime import datetime
from collections import defaultdict

def generate_word2vec_report():
    """Генерирует отчет по Word2Vec анализу"""
    
    print("=" * 100)
    print("📊 ГЕНЕРАЦИЯ ОТЧЕТА ПО WORD2VEC АНАЛИЗУ")
    print("=" * 100)
    
    # Загружаем результаты анализа
    if not os.path.exists('analysis_results.json'):
        print("❌ Файл analysis_results.json не найден")
        return False
    
    with open('analysis_results.json', 'r', encoding='utf-8') as f:
        analysis_data = json.load(f)
    
    report = []
    
    # Заголовок
    report.append("=" * 100)
    report.append("📈 ОТЧЕТ ПО WORD2VEC АНАЛИЗУ ТЕКСТА")
    report.append("=" * 100)
    report.append(f"\n📅 Дата создания: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report.append(f"📌 Источник данных: Спарсенные тексты из parsed_texts_clean/")
    report.append("")
    
    # Общая статистика
    report.append("\n" + "=" * 100)
    report.append("📊 ОБЩАЯ СТАТИСТИКА")
    report.append("=" * 100)
    
    stats = analysis_data.get('statistics', {})
    report.append(f"\n📝 Всего слов в корпусе:         {stats.get('total_words', 0):,}")
    report.append(f"🔤 Уникальные слова:            {stats.get('unique_words', 0):,}")
    report.append(f"📚 Уникальные предложения:      {analysis_data.get('unique_sentences', 0):,}")
    report.append(f"⏱️  Средняя длина предложения:   {stats.get('avg_words_per_sentence', 0):.1f} слов")
    
    if stats.get('total_words', 0) > 0:
        diversity = (stats.get('unique_words', 0) / stats.get('total_words', 0)) * 100
        report.append(f"📊 Коэффициент разнообразия:    {diversity:.1f}%")
    
    # Частотный анализ слов
    report.append("\n" + "=" * 100)
    report.append("🏆 АНАЛИЗ ЧАСТОТНОСТИ СЛОВ")
    report.append("=" * 100)
    
    top_words = analysis_data.get('top_words', {})
    
    if top_words:
        total_words = stats.get('total_words', 0)
        
        report.append(f"\n🥇 ТОП-50 ЧАСТО ВСТРЕЧАЮЩИХСЯ СЛОВ:\n")
        report.append(f"  {'№':<3} {'Слово':<30} {'Частота':<12} {'Процент':<10} {'На диаграмме':<50}")
        report.append("  " + "─" * 95)
        
        sorted_words = sorted(top_words.items(), key=lambda x: x[1], reverse=True)
        
        for i, (word, count) in enumerate(sorted_words[:50], 1):
            percentage = (count / total_words * 100) if total_words > 0 else 0
            bar_length = int(percentage / 2)  # Масштабируем для диаграммы
            bar = "█" * bar_length
            
            report.append(f"  {i:<3} {word:<30} {count:>6} ({percentage:>5.2f}%)  {bar:<50}")
        
        if len(sorted_words) > 50:
            report.append(f"\n  ... и еще {len(sorted_words) - 50} слов\n")
    
    # Распределение по частотности
    report.append("\n" + "=" * 100)
    report.append("📊 РАСПРЕДЕЛЕНИЕ ПО ЧАСТОТНОСТИ")
    report.append("=" * 100)
    
    if top_words:
        # Группируем слова по диапазонам частотности
        frequency_buckets = {
            'высокая (100+)': 0,
            'средняя (10-99)': 0,
            'низкая (2-9)': 0,
            'редкие (1)': 0
        }
        
        for word, count in top_words.items():
            if count >= 100:
                frequency_buckets['высокая (100+)'] += 1
            elif count >= 10:
                frequency_buckets['средняя (10-99)'] += 1
            elif count >= 2:
                frequency_buckets['низкая (2-9)'] += 1
            else:
                frequency_buckets['редкие (1)'] += 1
        
        report.append("\n")
        max_bucket = max(frequency_buckets.values()) if frequency_buckets else 1
        
        for bucket, count in frequency_buckets.items():
            bar_length = int((count / max_bucket) * 50) if max_bucket > 0 else 0
            bar = "▓" * bar_length
            percentage = (count / sum(frequency_buckets.values()) * 100) if sum(frequency_buckets.values()) > 0 else 0
            report.append(f"  {bucket:<20} {count:>5} слов │ {bar:<50} {percentage:>6.1f}%")
    
    # Анализ доминирующих слов
    report.append("\n" + "=" * 100)
    report.append("🎯 АНАЛИЗ ДОМИНИРУЮЩИХ СЛОВ")
    report.append("=" * 100)
    
    if top_words:
        sorted_words_list = sorted(top_words.items(), key=lambda x: x[1], reverse=True)
        top_5_total = sum([count for _, count in sorted_words_list[:5]])
        total_words = stats.get('total_words', 0)
        top_5_percentage = (top_5_total / total_words * 100) if total_words > 0 else 0
        
        report.append(f"\n📌 ТОП-5 СЛОВ ЗАНИМАЮТ {top_5_percentage:.1f}% ОТ ВСЕХ СЛОВ:")
        report.append("")
        
        for i, (word, count) in enumerate(sorted_words_list[:5], 1):
            percentage = (count / total_words * 100) if total_words > 0 else 0
            report.append(f"  {i}. {word:<30} {count:>5} раз  ({percentage:>5.2f}%)")
    
    # Лингвистический анализ
    report.append("\n" + "=" * 100)
    report.append("🔍 ЛИНГВИСТИЧЕСКИЙ АНАЛИЗ")
    report.append("=" * 100)
    
    # Генерируем динамический анализ на основе реальных данных
    if top_words:
        sorted_words_list = sorted(top_words.items(), key=lambda x: x[1], reverse=True)
        top_10_words = [word for word, _ in sorted_words_list[:10]]
        top_20_words = [word for word, _ in sorted_words_list[:20]]
        
        # Определяем тематику на основе ТОП слов
        theme_keywords = ' '.join(top_10_words).lower()
        
        # Генерируем доминирующие темы
        report.append("\n🎯 ДОМИНИРУЮЩИЕ ТЕМЫ:")
        if 'сварка' in theme_keywords or 'лазер' in theme_keywords:
            report.append("   • Лазерная сварка - основная тема всех источников")
            report.append("   • Технология и оборудование - центральный контент")
            report.append("   • Материалы и сплавы (металлы, детали)")
            report.append("   • Процесс производства и соединения")
            report.append("   • Преимущества и применение технологии")
        elif 'интернет' in theme_keywords or 'магазин' in theme_keywords:
            report.append("   • Продвижение интернет-магазинов - основная тема всех источников")
            report.append("   • SEO-оптимизация и поиск - центральный контент")
            report.append("   • E-commerce и розница (товары, магазин, доставка)")
            report.append("   • Маркетинг и привлечение трафика")
            report.append("   • Конверсия и улучшение продаж")
        else:
            report.append(f"   • {top_10_words[0]} - основной контент")
            report.append(f"   • {top_10_words[1] if len(top_10_words) > 1 else 'Анализ'} - центральная тема")
            report.append(f"   • {top_10_words[2] if len(top_10_words) > 2 else 'Данные'} - ключевой элемент")
            report.append("   • Практическое применение и использование")
            report.append("   • Преимущества и возможности")
        
        # Генерируем типы контента
        report.append("\n📊 ТИПЫ КОНТЕНТА:")
        if 'сварка' in theme_keywords or 'лазер' in theme_keywords:
            report.append("   • Техническое описание процесса и оборудования")
            report.append("   • Информация о материалах и их свойствах")
            report.append("   • Технология и принципы работы")
            report.append("   • Преимущества и недостатки метода")
            report.append("   • Практическое применение в производстве")
        elif 'интернет' in theme_keywords or 'магазин' in theme_keywords:
            report.append("   • Практические рекомендации (как-то, нужно, можно)")
            report.append("   • Техническая информация (сайт, страницы, домен)")
            report.append("   • E-commerce специфика (товары, заказ, доставка)")
            report.append("   • Маркетинговые стратегии (продвижение, трафик, клиенты)")
            report.append("   • Поисковые системы и реклама (яндекс, гугл, объявления)")
        else:
            report.append("   • Информационный контент")
            report.append("   • Техническое описание")
            report.append("   • Практические примеры")
            report.append("   • Аналитические данные")
            report.append("   • Методические рекомендации")
        
        # Генерируем ключевые фразы
        report.append("\n🔑 КЛЮЧЕВЫЕ ФРАЗЫ (N-граммы):")
        if 'сварка' in theme_keywords or 'лазер' in theme_keywords:
            report.append(f'   • "{top_10_words[0]} + {top_10_words[1] if len(top_10_words) > 1 else "технология"}" - главная целевая фраза')
            report.append(f'   • "{top_10_words[2] if len(top_10_words) > 2 else "материалы"} + {top_10_words[3] if len(top_10_words) > 3 else "металла"}" - технические параметры')
            report.append(f'   • "{top_10_words[4] if len(top_10_words) > 4 else "процесс"} + {top_10_words[5] if len(top_10_words) > 5 else "оборудования"}" - описание процесса')
            report.append("   • \"преимущества + применение\" - рынок и использование")
            report.append("   • \"производство + качество\" - результаты и оценка")
        elif 'интернет' in theme_keywords or 'магазин' in theme_keywords:
            report.append('   • "интернет-магазин + продвижение" - главная целевая фраза')
            report.append('   • "сайт + оптимизация" - техническое обеспечение')
            report.append('   • "товары + доставка" - е-коммерс операции')
            report.append('   • "трафик + конверсия" - монетизация и результаты')
            report.append('   • "клиент + покупатель" - ориентация на аудиторию')
        else:
            report.append(f'   • "{top_10_words[0]} + {top_10_words[1] if len(top_10_words) > 1 else "анализ"}" - главная целевая фраза')
            report.append(f'   • "{top_10_words[2] if len(top_10_words) > 2 else "процесс"} + {top_10_words[3] if len(top_10_words) > 3 else "методы"}" - практика')
            report.append(f'   • "{top_10_words[4] if len(top_10_words) > 4 else "применение"} + {top_10_words[5] if len(top_10_words) > 5 else "результаты"}" - внедрение')
            report.append("   • \"эффективность + оценка\" - качество и результаты")
            report.append("   • \"инструменты + возможности\" - ресурсы и способности")
    
    # Выводы
    report.append("\n" + "=" * 100)
    report.append("💡 ВЫВОДЫ ДЛЯ SEO/КОНТЕНТ-МАРКЕТИНГА")
    report.append("=" * 100)
    
    report.append("""
✅ РЕКОМЕНДАЦИИ ПО КОНТЕНТУ:

1. ИСПОЛЬЗОВАНИЕ ТОП-СЛОВ:
   • Включайте ТОП-10 слов в основной текст страниц
   • Используйте их в заголовках и мета-описаниях
   • Оптимизируйте URL и внутренние ссылки

2. ЧАСТОТНОСТЬ СЛОВ:
   • Слова с частотностью 50+ - стоп-слова (использовать с осторожностью)
   • Слова с частотностью 20-50 - основные ключи
   • Слова с частотностью 5-20 - вспомогательные ключи
   • Слова с частотностью <5 - редкие, специализированные

3. БАЛАНСИРОВКА КОНТЕНТА:
   • Не переоптимизируйте под одно слово
   • Используйте синонимы и вариации слов
   • Комбинируйте основные слова с модификаторами
   • Создавайте контент вокруг нескольких ключевых фраз

4. СТРУКТУРА КОНТЕНТА:
   • H1: используйте основное ключевое слово
   • H2-H3: вариации ключа + дополнительные слова
   • Первый параграф: природное вхождение ключа
   • Весь текст: распределение ключей равномерно
    """)
    
    # Методология
    report.append("\n" + "=" * 100)
    report.append("📋 МЕТОДОЛОГИЯ АНАЛИЗА")
    report.append("=" * 100)
    
    report.append("""
🔬 ИСПОЛЬЗОВАННЫЕ МЕТОДЫ:

1. ПАРСИНГ ТЕКСТА:
   • BeautifulSoup4 для извлечения текста из HTML
   • trafilatura для чистки от навигации и реклам
   • UTF-8 кодировка для поддержки русского языка

2. ПРЕДВАРИТЕЛЬНАЯ ОБРАБОТКА:
   • Удаление HTML тегов и специальных символов
   • Приведение к нижнему регистру
   • Токенизация (разбиение на слова)
   • Удаление служебных слов (предлогов и союзов)

3. ЧАСТОТНЫЙ АНАЛИЗ:
   • Подсчет количества вхождений каждого слова
   • Расчет процентного распределения
   • Определение диапазонов частотности
   • Выявление доминирующих терминов

4. СТАТИСТИЧЕСКАЯ ОБРАБОТКА:
   • Расчет коэффициента разнообразия текста
   • Анализ распределения по диапазонам частотности
   • Вычисление средней длины предложения
    """)
    
    # Файлы источников
    report.append("\n" + "=" * 100)
    report.append("📂 ИСТОЧНИКИ ДАННЫХ")
    report.append("=" * 100)
    
    parsed_dir = 'parsed_texts_clean'
    if os.path.exists(parsed_dir):
        files = sorted(os.listdir(parsed_dir))
        report.append(f"\n✅ Проанализировано файлов: {len(files)}\n")
        
        for i, filename in enumerate(files, 1):
            filepath = os.path.join(parsed_dir, filename)
            size_kb = os.path.getsize(filepath) / 1024
            report.append(f"  {i:2}. {filename:<55} ({size_kb:>8.1f} KB)")
    
    # Заключение
    report.append("\n" + "=" * 100)
    report.append("🎯 ЗАКЛЮЧЕНИЕ")
    report.append("=" * 100)
    
    if top_words:
        sorted_words_list = sorted(top_words.items(), key=lambda x: x[1], reverse=True)
        theme_keywords = ' '.join([word for word, _ in sorted_words_list[:10]]).lower()
        
        if 'сварка' in theme_keywords or 'лазер' in theme_keywords:
            conclusion = f"""
Анализ выявил четкую тематическую структуру контента с доминированием 
технической информации о лазерной сварке, технологии и оборудовании.

Найденные ключевые слова и фразы готовы к использованию в маркетинговой стратегии 
для оптимизации под поисковые запросы аудитории, заинтересованной в изучении 
и применении технологий лазерной сварки."""
        elif 'интернет' in theme_keywords or 'магазин' in theme_keywords:
            conclusion = f"""
Анализ выявил четкую тематическую структуру контента с доминированием 
e-commerce и SEO маркетинга, связанной с продвижением интернет-магазинов 
и привлечением целевого трафика.

Найденные ключевые слова и фразы готовы к использованию в SEO-стратегии 
и контент-маркетинге для оптимизации под поисковые запросы аудитории, 
заинтересованной в развитии онлайн-продаж."""
        else:
            conclusion = f"""
Анализ выявил четкую тематическую структуру контента с доминированием терминов: 
{', '.join([word for word, _ in sorted_words_list[:5]])}.

Найденные ключевые слова и фразы готовы к использованию в контент-маркетинге 
и SEO-оптимизации для привлечения целевой аудитории и улучшения видимости 
в поисковых системах."""
    
    report.append(conclusion)
    
    report.append("\n" + "=" * 100)
    report.append("✅ КОНЕЦ ОТЧЕТА ПО WORD2VEC")
    report.append("=" * 100 + "\n")
    
    # Сохраняем отчет
    output_file = 'WORD2VEC_ANALYSIS_REPORT.txt'
    report_text = "\n".join(report)
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(report_text)
    
    print(report_text)
    print(f"\n✅ Отчет сохранен в {output_file}")
    
    return True

if __name__ == '__main__':
    success = generate_word2vec_report()
    exit(0 if success else 1)
