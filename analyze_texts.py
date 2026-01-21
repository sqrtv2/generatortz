#!/usr/bin/env python3
"""
Анализ очищенных текстов про военную ипотеку
"""

import os
import re
from collections import Counter
import json

def analyze_texts():
    """Анализирует все текстовые файлы"""
    
    parsed_dir = 'parsed_texts_clean'
    files = sorted(os.listdir(parsed_dir))
    
    print("=" * 70)
    print("📊 АНАЛИЗ ТЕКСТОВ О ВОЕННОЙ ИПОТЕКЕ")
    print("=" * 70)
    
    # Загружаем все тексты
    all_text = ""
    files_info = []
    
    for filename in files:
        filepath = os.path.join(parsed_dir, filename)
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            text = f.read()
            all_text += " " + text
            
            word_count = len(text.split())
            char_count = len(text)
            files_info.append({
                'filename': filename,
                'words': word_count,
                'chars': char_count,
                'size_kb': char_count / 1024
            })
    
    # Статистика по файлам
    print(f"\n📄 СТАТИСТИКА ПО ФАЙЛАМ ({len(files)}):")
    total_words = 0
    total_chars = 0
    
    for info in sorted(files_info, key=lambda x: x['size_kb'], reverse=True)[:10]:
        print(f"  {info['filename'][:50]:<50} {info['size_kb']:>6.1f} KB ({info['words']:>5} слов)")
        total_words += info['words']
        total_chars += info['chars']
    
    print(f"\n  Итого: {total_chars:,} символов | {total_words:,} слов")
    
    # Очищаем текст для анализа
    text_lower = all_text.lower()
    text_lower = re.sub(r'[^а-яё\s]', ' ', text_lower)  # Оставляем только буквы
    words = text_lower.split()
    
    print(f"\n🔤 ОСНОВНАЯ СТАТИСТИКА:")
    print(f"  Всего слов: {len(words):,}")
    print(f"  Уникальных слов: {len(set(words)):,}")
    
    # Частотность ключевых терминов
    key_terms = {
        'ипотека': r'\bипотек\w*\b',
        'банк': r'\bбанк\w*\b',
        'кредит': r'\bкредит\w*\b',
        'участник': r'\bучастник\w*\b',
        'СВО': r'\bсво\b',
        'военный': r'\bвоенн\w*\b',
        'ставка': r'\bставк\w*\b',
        'процент': r'\bпроцент\w*\b',
        'вне сок': r'\bвнос\w*\b',
        'условие': r'\bусловие\w*\b',
        'льгота': r'\bльгот\w*\b',
        'рублей': r'\b(?:\d+\s+)?рубл\w*\b',
        'жилье': r'\bжил\w*\b',
        'документ': r'\bдокумент\w*\b',
        'требование': r'\bтребован\w*\b',
    }
    
    print(f"\n🔑 ЧАСТОТНОСТЬ КЛЮЧЕВЫХ ТЕРМИНОВ:")
    term_counts = {}
    
    for term, pattern in key_terms.items():
        count = len(re.findall(pattern, all_text, re.IGNORECASE))
        term_counts[term] = count
    
    for term, count in sorted(term_counts.items(), key=lambda x: x[1], reverse=True):
        if count > 0:
            print(f"  '{term}': {count:>4} раз")
    
    # Топ слова (исключая стопслова)
    stopwords = {
        'и', 'в', 'на', 'с', 'по', 'для', 'что', 'это', 'от', 'как', 
        'его', 'она', 'они', 'из', 'к', 'у', 'а', 'о', 'об', 'до',
        'при', 'за', 'или', 'через', 'без', 'да', 'нет', 'так',
        'может', 'может быть', 'есть', 'быть', 'если', 'то', 'же'
    }
    
    meaningful_words = [w for w in words if w not in stopwords and len(w) > 2]
    
    print(f"\n📈 ТОП-20 ЗНАЧИМЫХ СЛОВ:")
    word_freq = Counter(meaningful_words)
    
    for i, (word, count) in enumerate(word_freq.most_common(20), 1):
        print(f"  {i:2}. '{word}': {count:>4} раз")
    
    # Анализ тем
    topics = {
        'Условия ипотеки': [
            'ставка', 'процент', 'платеж', 'взнос', 'кредит', 'условие'
        ],
        'Категории получателей': [
            'участник', 'мобилизован', 'военный', 'погибший', 'инвалид',
            'волонтер', 'семья', 'дети'
        ],
        'Банки и услуги': [
            'банк', 'сбербанк', 'втб', 'россия', 'газпромбанк', 'условия',
            'оформление', 'заявка'
        ],
        'Жилищное обеспечение': [
            'жилье', 'квартира', 'дом', 'построить', 'вторичный', 'недвижимость',
            'территория', 'регион'
        ],
        'Льготы и поддержка': [
            'льгота', 'поддержка', 'субсидия', 'каникул', 'выплат',
            'помощь', 'программа'
        ],
        'Документы и требования': [
            'документ', 'требование', 'паспорт', 'справка', 'контракт',
            'кредитный', 'договор'
        ],
    }
    
    print(f"\n🎯 АНАЛИЗ ПО ТЕМАМ:")
    
    for topic, keywords in topics.items():
        topic_count = 0
        for keyword in keywords:
            pattern = keyword + r'\w*'
            count = len(re.findall(pattern, all_text, re.IGNORECASE))
            topic_count += count
        
        print(f"  {topic}: {topic_count} упоминаний")
    
    # Сохраняем результаты
    results = {
        'total_files': len(files),
        'total_words': len(words),
        'unique_words': len(set(words)),
        'total_chars': total_chars,
        'key_terms': term_counts,
        'top_words': dict(word_freq.most_common(50)),
        'topics': {topic: sum(len(re.findall(kw + r'\w*', all_text, re.IGNORECASE)) for kw in keywords) 
                   for topic, keywords in topics.items()},
        'files_info': files_info
    }
    
    with open('analysis_results.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"\n💾 РЕЗУЛЬТАТЫ СОХРАНЕНЫ: analysis_results.json")
    print("=" * 70)

if __name__ == '__main__':
    analyze_texts()
