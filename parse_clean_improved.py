#!/usr/bin/env python3
"""
Улучшенный парсер с использованием BeautifulSoup4
Извлекает только основной контент без HTML-мусора
"""

import os
import sys
import time
import re
import argparse
from urllib.parse import urlparse
from bs4 import BeautifulSoup
import trafilatura
from http_client import HTTPClient

def extract_headings(html):
    """
    Извлекает заголовки h1, h2, h3, h4 из HTML
    Фильтрует навигацию, контакты и неважный контент
    
    Returns:
        dict: {h1: [...], h2: [...], h3: [...], h4: [...]}
    """
    if not html:
        return {'h1': [], 'h2': [], 'h3': [], 'h4': []}
    
    # Слова, которые указывают на навигацию и шум (игнорируются)
    ignore_keywords = [
        'контакт', 'телефон', 'email', 'адрес', 'карта', 'оставить заявку',
        'выберите', 'город', 'регион', 'доставка', 'меню', 'навигац', 'поиск',
        'войти', 'регистр', 'подписк', 'соц сет', 'поделиться', 'скидк', 'акц',
        'сравн', 'избранн', 'корзин', 'оплат', 'товар', 'цена', 'купить',
        'форм', 'заполнит', 'обратн', 'отправ', 'помощь', 'faq', 'лицензи',
        'политик', 'конфиденц', 'условия', 'об авторе', 'категория', 'популярн',
        'рекомендац', 'показать ещё', 'загрузить', 'ещё', 'далее', 'назад',
        'страница', 'архив', 'тег', 'автор', 'дата', 'комментарий', 'отзыв',
        'оценка', 'рейтинг', 'реклама', 'спонсор', 'партнер', 'логотип',
        'заключение', 'итоги', 'резюме', 'выводы', 'итог', 'конец'
    ]
    
    try:
        soup = BeautifulSoup(html, 'html.parser')
        
        # Удаляем заголовки из навигационных элементов
        for nav_elem in soup.find_all(['nav', 'header', 'footer']):
            nav_elem.decompose()
        
        # Извлекаем заголовки с фильтрацией
        def filter_heading(text):
            if not text or len(text.strip()) < 2:
                return False
            text_lower = text.lower()
            # Проверяем, содержит ли заголовок ключевые слова для игнорирования
            for keyword in ignore_keywords:
                if keyword in text_lower:
                    return False
            return True
        
        headings = {
            'h1': [h.get_text(strip=True) for h in soup.find_all('h1') if filter_heading(h.get_text(strip=True))],
            'h2': [h.get_text(strip=True) for h in soup.find_all('h2') if filter_heading(h.get_text(strip=True))],
            'h3': [h.get_text(strip=True) for h in soup.find_all('h3') if filter_heading(h.get_text(strip=True))],
            'h4': [h.get_text(strip=True) for h in soup.find_all('h4') if filter_heading(h.get_text(strip=True))],
        }
        
        return headings
    
    except Exception as e:
        print(f"  ⚠️  Ошибка извлечения заголовков: {e}")
        return {'h1': [], 'h2': [], 'h3': [], 'h4': []}

def extract_main_content(html):
    """
    Извлекает основной контент из HTML через trafilatura.
    При ошибке использует fallback на BeautifulSoup.
    """
    if not html:
        return ""

    try:
        text = trafilatura.extract(html, include_comments=False, include_tables=False)
        if text:
            return text.strip()
    except Exception as e:
        print(f"  ⚠️  Ошибка trafilatura: {e}")

    # Fallback: старый парсер на BeautifulSoup
    try:
        soup = BeautifulSoup(html, 'html.parser')

        # Удаляем вредные элементы
        bad_tags = ['script', 'style', 'nav', 'header', 'footer', 'form',
                    'button', 'meta', 'link', 'svg', 'noscript']
        for tag in bad_tags:
            for element in soup.find_all(tag):
                element.decompose()

        # Удаляем элементы с common class names (navigation, menu, etc.)
        bad_classes = ['nav', 'menu', 'sidebar', 'header', 'footer', 'advertisement',
                       'ads', 'social', 'share', 'comment', 'related', 'breadcrumb',
                       'login', 'subscribe']

        for class_name in bad_classes:
            for element in soup.find_all(class_=re.compile(class_name, re.I)):
                element.decompose()

        # Пытаемся найти основной контент
        content = None

        for selector in ['article', 'main', '[role="main"]', '.content', '.post-content',
                         '.entry-content', '.page-content', '.text-content']:
            element = soup.select_one(selector)
            if element:
                content = element
                break

        # Если ничего не нашли, берем body
        if not content:
            content = soup.find('body') or soup

        # Извлекаем только текст
        text = content.get_text(separator='\n', strip=True)

        # Очищаем от лишних пробелов и новых строк
        lines = [line.strip() for line in text.split('\n') if line.strip()]

        # Удаляем дубли строк (иногда меню повторяется)
        unique_lines = []
        seen = set()
        for line in lines:
            if line not in seen and len(line) > 3:
                seen.add(line)
                unique_lines.append(line)

        return '\n'.join(unique_lines)

    except Exception as e:
        print(f"  ⚠️  Ошибка парсинга: {e}")
        return ""

def sanitize_filename(url):
    """Создает имя файла из URL"""
    parsed = urlparse(url)
    domain = parsed.netloc.replace('www.', '')
    path = parsed.path.strip('/').replace('/', '_')[:50]
    
    if path:
        filename = f"{domain}_{path}.txt"
    else:
        filename = f"{domain}.txt"
    
    filename = "".join(c if c.isalnum() or c in '._-' else '_' for c in filename)
    return filename[:100]

def parse_and_save(extract_headings_enabled=True):
    """Парсит каждый URL и сохраняет в отдельный файл"""
    
    output_dir = 'parsed_texts_clean'
    headings_dir = 'parsed_headings'
    os.makedirs(output_dir, exist_ok=True)
    if extract_headings_enabled:
        os.makedirs(headings_dir, exist_ok=True)
    
    # Загружаем URLs
    with open('urls.txt', 'r', encoding='utf-8') as f:
        urls = [line.strip() for line in f if line.strip()]
    
    print(f"=" * 70)
    if extract_headings_enabled:
        print(f"🌐 ПАРСИНГ {len(urls)} САЙТОВ (ПАРСЕР + ЗАГОЛОВКИ)")
    else:
        print(f"🌐 ПАРСИНГ {len(urls)} САЙТОВ (ПАРСЕР БЕЗ ЗАГОЛОВКОВ)")
    print(f"=" * 70)
    
    http_client = HTTPClient()
    
    success_count = 0
    failed_urls = []
    all_headings = {}
    
    for idx, url in enumerate(urls, 1):
        print(f"\n[{idx}/{len(urls)}] {url[:60]}...")
        
        try:
            # Получаем HTML
            response = http_client.get(url)
            
            if response is None:
                print(f"  ❌ Не удалось получить ответ")
                failed_urls.append((url, "Нет ответа от сервера"))
                continue
            
            if response.status_code != 200:
                print(f"  ❌ HTTP {response.status_code}")
                failed_urls.append((url, f"HTTP {response.status_code}"))
                continue
            
            html = response.text
            
            # Парсим контент УЛУЧШЕННЫМ методом
            content = extract_main_content(html)
            
            if not content or len(content.strip()) < 100:
                print(f"  ⚠️  Слишком мало контента ({len(content)} символов)")
                failed_urls.append((url, "Недостаточно контента"))
                continue
            
            # Извлекаем заголовки (если включено)
            headings = None
            if extract_headings_enabled:
                headings = extract_headings(html)
                all_headings[url] = headings
            
            # Сохраняем контент в файл
            filename = sanitize_filename(url)
            filepath = os.path.join(output_dir, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            
            # Сохраняем заголовки в JSON
            if extract_headings_enabled and headings is not None:
                import json
                headings_filepath = os.path.join(headings_dir, filename.replace('.txt', '_headings.json'))
                with open(headings_filepath, 'w', encoding='utf-8') as f:
                    json.dump(headings, f, ensure_ascii=False, indent=2)
            
            size_kb = len(content) / 1024
            lines = len(content.split('\n'))
            
            # Считаем количество заголовков
            h_count = sum(len(v) for v in headings.values()) if headings else 0
            
            print(f"  ✅ Сохранено: {filename}")
            print(f"     Размер: {size_kb:.1f} KB | Строк: {lines}")
            if extract_headings_enabled:
                print(f"     Заголовки: {h_count} (H1:{len(headings['h1'])} H2:{len(headings['h2'])} H3:{len(headings['h3'])} H4:{len(headings['h4'])})")
            success_count += 1
            
            time.sleep(0.3)
            
        except Exception as e:
            print(f"  ❌ Ошибка: {e}")
            failed_urls.append((url, str(e)))
    
    # Сохраняем все заголовки в единый JSON
    if extract_headings_enabled:
        import json
        with open('all_headings.json', 'w', encoding='utf-8') as f:
            json.dump(all_headings, f, ensure_ascii=False, indent=2)
    
    print(f"\n" + "=" * 70)
    print(f"✨ РЕЗУЛЬТАТЫ:")
    print(f"=" * 70)
    print(f"  ✅ Успешно: {success_count}/{len(urls)}")
    print(f"  ❌ Ошибок: {len(failed_urls)}/{len(urls)}")
    print(f"  📁 Контент: {output_dir}/")
    if extract_headings_enabled:
        print(f"  🏷️  Заголовки: {headings_dir}/")
        print(f"  📊 Все заголовки: all_headings.json")
    else:
        print(f"  🏷️  Заголовки: отключены")
    
    if failed_urls:
        print(f"\n⚠️  ОШИБКИ:")
        for url, reason in failed_urls:
            print(f"  • {url[:60]}... - {reason}")
    
    # Показываем список сохраненных файлов
    files = os.listdir(output_dir)
    print(f"\n📄 СОХРАНЕННЫЕ ФАЙЛЫ КОНТЕНТА ({len(files)}):")
    total_size = 0
    for i, filename in enumerate(sorted(files)[:10], 1):
        filepath = os.path.join(output_dir, filename)
        size_kb = os.path.getsize(filepath) / 1024
        total_size += size_kb
        print(f"  {i}. {filename} ({size_kb:.1f} KB)")
    
    if len(files) > 10:
        for filename in sorted(files)[10:]:
            filepath = os.path.join(output_dir, filename)
            size_kb = os.path.getsize(filepath) / 1024
            total_size += size_kb
        print(f"  ... и еще {len(files) - 10} файлов")
    
    print(f"\n  Итого контента: {total_size:.1f} KB")
    
    # Статистика заголовков
    if extract_headings_enabled:
        h_files = os.listdir(headings_dir)
        print(f"\n🏷️  СОХРАНЕННЫЕ ФАЙЛЫ ЗАГОЛОВКОВ ({len(h_files)}):")
        print(f"  📊 all_headings.json - общий файл со всеми заголовками")
        
        # Общая статистика заголовков
        total_h1 = sum(len(h['h1']) for h in all_headings.values())
        total_h2 = sum(len(h['h2']) for h in all_headings.values())
        total_h3 = sum(len(h['h3']) for h in all_headings.values())
        total_h4 = sum(len(h['h4']) for h in all_headings.values())
        
        print(f"\n📊 СТАТИСТИКА ЗАГОЛОВКОВ:")
        print(f"  H1: {total_h1} заголовков")
        print(f"  H2: {total_h2} заголовков")
        print(f"  H3: {total_h3} заголовков")
        print(f"  H4: {total_h4} заголовков")
        print(f"  Всего: {total_h1 + total_h2 + total_h3 + total_h4} заголовков")

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Парсер сайтов из urls.txt")
    parser.add_argument('--no-headings', action='store_true', help='Не извлекать заголовки H1-H4')
    args = parser.parse_args()
    parse_and_save(extract_headings_enabled=not args.no_headings)
