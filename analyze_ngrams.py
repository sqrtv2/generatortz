#!/usr/bin/env python3
"""
Анализ n-грамм на основе спарсенных текстов и списка ключевых фраз.
Создает два отчета:
- ngram_analysis.json
- NGRAM_ANALYSIS_REPORT.txt
"""

import os
import re
import json
from collections import Counter

PARSED_DIR = 'parsed_texts_clean'
KEYWORDS_FILE = 'keywords.txt'
OUTPUT_JSON = 'ngram_analysis.json'
OUTPUT_REPORT = 'NGRAM_ANALYSIS_REPORT.txt'


def normalize_text(text: str) -> str:
    text = text.lower().replace('ё', 'е')
    text = re.sub(r'[^а-яa-z\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def load_keywords():
    if not os.path.exists(KEYWORDS_FILE):
        return []
    with open(KEYWORDS_FILE, 'r', encoding='utf-8') as f:
        return [line.strip() for line in f if line.strip()]


def build_keyword_patterns(keywords):
    patterns = {}
    for phrase in keywords:
        normalized = normalize_text(phrase)
        if not normalized:
            continue
        words = normalized.split()
        if not words:
            continue
        pattern = r'\b' + r'\s+'.join(map(re.escape, words)) + r'\b'
        patterns[phrase] = re.compile(pattern, flags=re.IGNORECASE)
    return patterns


def generate_ngrams(tokens, n=2):
    return [' '.join(tokens[i:i+n]) for i in range(len(tokens) - n + 1)]


def analyze_ngrams():
    if not os.path.exists(PARSED_DIR):
        print(f"❌ Не найдена папка: {PARSED_DIR}")
        return False

    files = sorted([f for f in os.listdir(PARSED_DIR) if f.endswith('.txt')])
    if not files:
        print(f"❌ Нет файлов для анализа в {PARSED_DIR}")
        return False

    all_text = []
    files_info = []

    for filename in files:
        filepath = os.path.join(PARSED_DIR, filename)
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            text = f.read()
            all_text.append(text)
            files_info.append(filename)

    combined_text = normalize_text(' '.join(all_text))
    tokens = combined_text.split()

    keywords = load_keywords()
    keyword_patterns = build_keyword_patterns(keywords)
    keyword_counts = {}

    for phrase, pattern in keyword_patterns.items():
        keyword_counts[phrase] = len(pattern.findall(combined_text))

    # Биграммы и триграммы
    bigrams = Counter(generate_ngrams(tokens, 2))
    trigrams = Counter(generate_ngrams(tokens, 3))

    top_bigrams = [{'ngram': ngram, 'count': count} for ngram, count in bigrams.most_common(30)]
    top_trigrams = [{'ngram': ngram, 'count': count} for ngram, count in trigrams.most_common(30)]

    results = {
        'total_files': len(files_info),
        'total_tokens': len(tokens),
        'keywords': keyword_counts,
        'top_bigrams': top_bigrams,
        'top_trigrams': top_trigrams,
        'files': files_info
    }

    with open(OUTPUT_JSON, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    # Текстовый отчет
    report_lines = []
    report_lines.append("=" * 80)
    report_lines.append("🧩 N-ГРАММНЫЙ АНАЛИЗ")
    report_lines.append("=" * 80)
    report_lines.append(f"Файлов: {len(files_info)}")
    report_lines.append(f"Всего токенов: {len(tokens)}")

    report_lines.append("\n🔑 КЛЮЧЕВЫЕ ФРАЗЫ (из keywords.txt):")
    for phrase, count in sorted(keyword_counts.items(), key=lambda x: x[1], reverse=True):
        if count > 0:
            report_lines.append(f"  • {phrase}: {count}")
    if all(c == 0 for c in keyword_counts.values()):
        report_lines.append("  (совпадений не найдено)")

    report_lines.append("\n📈 ТОП-30 БИГРАММ:")
    for item in top_bigrams:
        report_lines.append(f"  • {item['ngram']}: {item['count']}")

    report_lines.append("\n📈 ТОП-30 ТРИГРАММ:")
    for item in top_trigrams:
        report_lines.append(f"  • {item['ngram']}: {item['count']}")

    report_lines.append("\n📄 ИСТОЧНИКИ:")
    for i, filename in enumerate(files_info, 1):
        report_lines.append(f"  {i}. {filename}")

    report_text = "\n".join(report_lines)
    with open(OUTPUT_REPORT, 'w', encoding='utf-8') as f:
        f.write(report_text)

    print(report_text)
    print(f"\n✅ JSON отчет: {OUTPUT_JSON}")
    print(f"✅ Текстовый отчет: {OUTPUT_REPORT}")
    return True


if __name__ == '__main__':
    analyze_ngrams()
