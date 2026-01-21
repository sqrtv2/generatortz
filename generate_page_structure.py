#!/usr/bin/env python3
"""
Генерирует структуру новой страницы на основе заголовков
Использует Google Cloud NLP API для анализа заголовков
и Vertex AI для умного структурирования
"""

import json
import os
from collections import Counter
from google.cloud import language_v1
import vertexai
from vertexai.generative_models import GenerativeModel

# --- НАСТРОЙКИ ---
PROJECT_ID = "elite-magpie-484909-t6"
LOCATION = "us-central1"

os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "key.json"

def load_all_headings():
    """Загружает все заголовки из JSON файла"""
    if not os.path.exists('all_headings.json'):
        print("❌ Файл all_headings.json не найден!")
        print("   Запустите: python3 parse_clean_improved.py")
        return None
    
    with open('all_headings.json', 'r', encoding='utf-8') as f:
        return json.load(f)

def analyze_heading_entities(heading):
    """Анализирует заголовок через Google Cloud NLP API"""
    try:
        client = language_v1.LanguageServiceClient()
        
        document = language_v1.Document(
            content=heading,
            type_=language_v1.Document.Type.PLAIN_TEXT,
            language="ru"
        )
        
        response = client.analyze_entities(document=document)
        
        entities = []
        for entity in response.entities:
            entities.append({
                'name': entity.name,
                'type': language_v1.Entity.Type(entity.type_).name,
                'salience': entity.salience
            })
        
        return entities
    
    except Exception as e:
        print(f"  ⚠️  Ошибка анализа: {e}")
        return []

def generate_structure_with_gemini(all_headings_data):
    """Использует Vertex AI Gemini для генерации структуры"""
    
    # Подготавливаем данные для анализа
    headings_summary = {
        'total_h1': 0,
        'total_h2': 0,
        'total_h3': 0,
        'total_h4': 0,
        'h1_list': [],
        'h2_list': [],
        'h3_list': [],
        'h4_list': [],
    }
    
    for url, headings in all_headings_data.items():
        headings_summary['total_h1'] += len(headings['h1'])
        headings_summary['total_h2'] += len(headings['h2'])
        headings_summary['total_h3'] += len(headings['h3'])
        headings_summary['total_h4'] += len(headings['h4'])
        
        headings_summary['h1_list'].extend(headings['h1'])
        headings_summary['h2_list'].extend(headings['h2'])
        headings_summary['h3_list'].extend(headings['h3'])
        headings_summary['h4_list'].extend(headings['h4'])
    
    # Подготавливаем самые частые заголовки
    h1_counter = Counter(headings_summary['h1_list'])
    h2_counter = Counter(headings_summary['h2_list'])
    h3_counter = Counter(headings_summary['h3_list'])
    
    top_h1 = h1_counter.most_common(5)
    top_h2 = h2_counter.most_common(10)
    top_h3 = h3_counter.most_common(15)
    
    # Форматируем заголовки для вывода
    top_h1_text = "\n".join([f"- {title}: {count} раз" for title, count in top_h1])
    top_h2_text = "\n".join([f"- {title}: {count} раз" for title, count in top_h2])
    top_h3_text = "\n".join([f"- {title}: {count} раз" for title, count in top_h3])
    
    # Инициализируем Vertex AI
    vertexai.init(project=PROJECT_ID, location=LOCATION)
    model = GenerativeModel("gemini-2.0-flash-001")
    
    prompt = f"""
    На основе следующих заголовков со сборки веб-сайтов, создай структуру для новой оптимальной страницы.
    
    ⚠️ ВАЖНО: ИГНОРИРУЙ любую информацию о:
    - Контактах, телефонах, адресах, картах
    - Навигации, меню, поиске
    - Выборе города, региона, доставке
    - Регистрации, входе, подписках
    - Ценах, скидках, акциях, товарах
    - Комментариях, отзывах, рейтингах
    - Социальных сетях, поделиться
    - Лицензиях, политике конфиденциальности
    - Реламе, спонсорах, партнерах
    
    Фокусируйся ТОЛЬКО на тематическом контенте, основной информации и образовательном материале!
    
    СТАТИСТИКА ЗАГОЛОВКОВ:
    - H1: {headings_summary['total_h1']} заголовков
    - H2: {headings_summary['total_h2']} заголовков
    - H3: {headings_summary['total_h3']} заголовков
    - H4: {headings_summary['total_h4']} заголовков
    
    САМЫЕ ЧАСТЫЕ H1 ЗАГОЛОВКИ (главные темы):
    {top_h1_text}
    
    САМЫЕ ЧАСТЫЕ H2 ЗАГОЛОВКИ (основные разделы):
    {top_h2_text}
    
    САМЫЕ ЧАСТЫЕ H3 ЗАГОЛОВКИ (подразделы):
    {top_h3_text}
    
    ЗАДАЧА:
    1. Проанализируй все заголовки и определи основные темы и подтемы ПО ТЕМЕ (игнорируя навигацию)
    2. Создай оптимальную иерархическую структуру новой страницы
    3. Предложи наиболее релевантные заголовки H1, H2, H3, H4
    4. Объедини похожие разделы и удали дубликаты
    5. Используй ТОЛЬКО заголовки, которые относятся к основному контенту
    6. Предложи структуру в формате:
    
    # РЕКОМЕНДУЕМАЯ СТРУКТУРА СТРАНИЦЫ
    
    H1: [основной заголовок на основе самых частых]
      H2: [раздел 1]
        H3: [подраздел 1.1]
        H3: [подраздел 1.2]
      H2: [раздел 2]
        H3: [подраздел 2.1]
        H3: [подраздел 2.2]
    
    Также предоставь обоснование выбора этой структуры и анализ самых важных тем.
    """
    
    response = model.generate_content(prompt)
    return response.text

def save_page_structure(structure_content, filename="GENERATED_PAGE_STRUCTURE.txt"):
    """Сохраняет сгенерированную структуру"""
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(structure_content)
    print(f"✅ Структура сохранена в: {filename}")

def generate_html_structure(all_headings_data):
    """Генерирует HTML структуру на основе заголовков"""
    
    # Подготавливаем уникальные и частые заголовки
    h1_counter = Counter([h for headings in all_headings_data.values() for h in headings['h1']])
    h2_counter = Counter([h for headings in all_headings_data.values() for h in headings['h2']])
    h3_counter = Counter([h for headings in all_headings_data.values() for h in headings['h3']])
    
    # Подсчитываем количество заголовков
    h1_count = sum(len(h['h1']) for h in all_headings_data.values())
    h2_count = sum(len(h['h2']) for h in all_headings_data.values())
    h3_count = sum(len(h['h3']) for h in all_headings_data.values())
    h4_count = sum(len(h['h4']) for h in all_headings_data.values())
    
    html_content = """<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Сгенерированная страница</title>
    <style>
        body {{ font-family: Arial, sans-serif; line-height: 1.6; max-width: 1200px; margin: 0 auto; padding: 20px; }}
        h1 {{ color: #333; border-bottom: 3px solid #007bff; padding-bottom: 10px; }}
        h2 {{ color: #555; margin-top: 30px; border-left: 4px solid #007bff; padding-left: 10px; }}
        h3 {{ color: #777; }}
        .toc {{ background: #f8f9fa; padding: 15px; border-radius: 5px; margin: 20px 0; }}
        .toc a {{ display: block; margin: 5px 0; color: #007bff; text-decoration: none; }}
        .stats {{ background: #e7f3ff; padding: 15px; border-radius: 5px; margin: 20px 0; }}
        .stats h4 {{ margin: 10px 0; }}
    </style>
</head>
<body>
    <div class="stats">
        <h4>📊 Статистика анализа</h4>
        <p>Всего H1: {h1}, H2: {h2}, H3: {h3}, H4: {h4}</p>
    </div>
    
    <h1>Оптимальная структура страницы</h1>
    
    <div class="toc">
        <h3>📑 Оглавление</h3>
""".format(h1=h1_count, h2=h2_count, h3=h3_count, h4=h4_count)
    
    # Добавляем самые частые H2 заголовки как оглавление
    for h2_title, count in h2_counter.most_common(15):
        safe_id = h2_title.replace(' ', '_').replace('#', '')
        html_content += f'        <a href="#{safe_id}">{h2_title}</a>\n'
    
    html_content += "    </div>\n\n"
    
    # Добавляем самые частые разделы
    for h2_title, count in h2_counter.most_common(10):
        safe_id = h2_title.replace(' ', '_').replace('#', '')
        html_content += f'    <h2 id="{safe_id}">{h2_title} (упоминаний: {count})</h2>\n'
        html_content += f'    <p>Этот раздел встречается в {count} источниках. Содержит важную информацию по теме.</p>\n'
        
        # Добавляем связанные H3
        related_h3 = []
        for headings in all_headings_data.values():
            if any(h2_title.lower() in h3.lower() or h3.lower() in h2_title.lower() for h3 in headings['h3']):
                related_h3.extend(headings['h3'])
        
        if related_h3:
            html_content += '    <ul>\n'
            for h3_title in list(dict.fromkeys(related_h3))[:5]:  # Уникальные, максимум 5
                html_content += f'        <li>{h3_title}</li>\n'
            html_content += '    </ul>\n'
        
        html_content += '\n'
    
    html_content += """
    <hr>
    <footer>
        <p><small>Структура сгенерирована автоматически на основе анализа заголовков из источников.</small></p>
    </footer>
</body>
</html>
"""
    
    return html_content

def main():
    print("=" * 70)
    print("🏗️  ГЕНЕРАТОР СТРУКТУРЫ СТРАНИЦЫ")
    print("=" * 70)
    
    # Загружаем заголовки
    print("\n📂 Загрузка заголовков...")
    all_headings_data = load_all_headings()
    
    if not all_headings_data:
        return
    
    # Статистика
    print("\n📊 СТАТИСТИКА:")
    total_h1 = sum(len(h['h1']) for h in all_headings_data.values())
    total_h2 = sum(len(h['h2']) for h in all_headings_data.values())
    total_h3 = sum(len(h['h3']) for h in all_headings_data.values())
    total_h4 = sum(len(h['h4']) for h in all_headings_data.values())
    
    print(f"  📌 Источников: {len(all_headings_data)}")
    print(f"  H1: {total_h1} заголовков")
    print(f"  H2: {total_h2} заголовков")
    print(f"  H3: {total_h3} заголовков")
    print(f"  H4: {total_h4} заголовков")
    print(f"  Всего: {total_h1 + total_h2 + total_h3 + total_h4} заголовков")
    
    # Генерируем структуру с Gemini
    print("\n🤖 Генерация структуры с помощью Gemini...")
    try:
        structure = generate_structure_with_gemini(all_headings_data)
        save_page_structure(structure)
        print("\n✅ Структура успешно сгенерирована!")
        print("\nПредпросмотр:")
        print("-" * 70)
        print(structure[:1000])
        if len(structure) > 1000:
            print("...")
    except Exception as e:
        print(f"❌ Ошибка при генерации структуры: {e}")
    
    # Генерируем HTML
    print("\n📄 Генерация HTML страницы...")
    html_structure = generate_html_structure(all_headings_data)
    html_filename = "GENERATED_PAGE_STRUCTURE.html"
    with open(html_filename, 'w', encoding='utf-8') as f:
        f.write(html_structure)
    print(f"✅ HTML структура сохранена в: {html_filename}")
    
    print("\n" + "=" * 70)
    print("✨ ЗАВЕРШЕНО!")
    print("=" * 70)

if __name__ == '__main__':
    main()
