#!/usr/bin/env python3
"""
Сравнение экстракторов контента:
- текущий extract_main_content (BeautifulSoup)
- trafilatura

Отчет сохраняется в extractor_comparison_report.txt и extractor_comparison.json
"""

import json
import os
import re
from collections import defaultdict

import trafilatura

from http_client import HTTPClient
from parse_clean_improved import extract_main_content

URLS_FILE = 'urls.txt'
REPORT_TXT = 'EXTRACTOR_COMPARISON_REPORT.txt'
REPORT_JSON = 'extractor_comparison.json'


def normalize_text(text: str) -> str:
    text = text.lower().replace('ё', 'е')
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def word_count(text: str) -> int:
    if not text:
        return 0
    return len(normalize_text(text).split())


def compare():
    if not os.path.exists(URLS_FILE):
        print(f"❌ Не найден файл {URLS_FILE}")
        return False

    with open(URLS_FILE, 'r', encoding='utf-8') as f:
        urls = [line.strip() for line in f if line.strip()]

    if not urls:
        print("❌ Список URL пуст")
        return False

    http_client = HTTPClient()
    results = []
    agg = defaultdict(int)

    for idx, url in enumerate(urls, 1):
        print(f"[{idx}/{len(urls)}] {url}")
        res = http_client.get(url)
        if res is None or res.status_code != 200:
            results.append({
                'url': url,
                'status': res.status_code if res else None,
                'error': 'fetch_failed'
            })
            continue

        html = res.text

        bs_text = extract_main_content(html) or ""
        tf_text = trafilatura.extract(html, include_comments=False, include_tables=False) or ""

        bs_words = word_count(bs_text)
        tf_words = word_count(tf_text)

        agg['total_urls'] += 1
        agg['bs_words'] += bs_words
        agg['tf_words'] += tf_words
        if tf_words > bs_words:
            agg['trafilatura_better'] += 1
        elif bs_words > tf_words:
            agg['bs_better'] += 1
        else:
            agg['equal'] += 1

        results.append({
            'url': url,
            'status': res.status_code,
            'bs_words': bs_words,
            'tf_words': tf_words,
            'bs_chars': len(bs_text),
            'tf_chars': len(tf_text)
        })

    report = []
    report.append("=" * 80)
    report.append("🔎 СРАВНЕНИЕ ЭКСТРАКТОРОВ КОНТЕНТА")
    report.append("=" * 80)
    report.append(f"URL обработано: {agg['total_urls']}")
    report.append(f"Суммарно слов (BS): {agg['bs_words']}")
    report.append(f"Суммарно слов (trafilatura): {agg['tf_words']}")
    report.append(f"trafilatura лучше: {agg['trafilatura_better']}")
    report.append(f"BeautifulSoup лучше: {agg['bs_better']}")
    report.append(f"Равенство: {agg['equal']}")

    report.append("\nДетали по URL:")
    for item in results:
        if item.get('error'):
            report.append(f"- {item['url']} -> ошибка загрузки")
            continue
        report.append(
            f"- {item['url']} | BS: {item['bs_words']} слов, {item['bs_chars']} симв | "
            f"TRF: {item['tf_words']} слов, {item['tf_chars']} симв"
        )

    report_text = "\n".join(report)
    with open(REPORT_TXT, 'w', encoding='utf-8') as f:
        f.write(report_text)

    with open(REPORT_JSON, 'w', encoding='utf-8') as f:
        json.dump({'summary': dict(agg), 'results': results}, f, ensure_ascii=False, indent=2)

    print(report_text)
    print(f"\n✅ Отчет: {REPORT_TXT}")
    print(f"✅ JSON: {REPORT_JSON}")
    return True


if __name__ == '__main__':
    compare()
