#!/usr/bin/env python3
from generate_content_structure import ContentStructureGenerator
import json
import os

config_file = 'content_config.json'
if os.path.exists(config_file):
    with open(config_file, 'r', encoding='utf-8') as f:
        config = json.load(f)
else:
    config = {
        'headings_file': 'all_headings.json',
        'vertex_ai_file': 'vertex_ai_entities.json',
        'google_nlp_file': 'google_nlp_entities_analysis.json',
        'word2vec_file': 'WORD2VEC_ANALYSIS_REPORT.txt',
        'keywords_file': 'keywords.txt',
        'ngram_file': 'ngram_analysis.json',
        'output_file': 'CONTENT_STRUCTURE.txt'
    }

gen = ContentStructureGenerator(config)
if not gen.load_reports():
    raise SystemExit('reports not loaded')
insights = gen.extract_key_insights()

structure = insights.get('structure', {})
h2_sections = "\n".join(f"- {s}" for s in structure.get('h2_sections', []))
h3_subsections = "\n".join(f"- {s}" for s in structure.get('h3_subsections', [])[:10])
headings_disabled = not structure.get('h2_sections') and not structure.get('h3_subsections')

vertex_entities_list = insights.get('vertex_ai_entities', [])
if not vertex_entities_list:
    vertex_entities_list = [{'name': k, 'type': 'KEYPHRASE', 'mentions': ''} for k in insights.get('keywords', [])[:10]]
vertex_entities = "\n".join(
    f"- {e['name']} ({e['type']}): {e['mentions']} упоминаний" if e.get('mentions', '') != '' else f"- {e['name']} ({e['type']})"
    for e in vertex_entities_list[:10]
)

google_entities_list = insights.get('google_nlp_entities', [])
if len(google_entities_list) < 15:
    supplement = [item.get('ngram') for item in insights.get('ngrams', {}).get('top_trigrams', []) if item.get('ngram')]
    google_entities_list = (google_entities_list + supplement)[:15]
google_entities = "\n".join(f"- {e}" for e in google_entities_list[:15])

top_words_list = insights.get('top_words', [])
if not top_words_list:
    top_words_list = [item.get('ngram') for item in insights.get('ngrams', {}).get('top_bigrams', [])[:10] if item.get('ngram')]
top_words = "\n".join(f"- {w}" for w in top_words_list[:10])
keywords_list = "\n".join(f"- {k}" for k in insights.get('keywords', [])[:20])
ngram_keywords = "\n".join(
    f"- {phrase}: {count}" for phrase, count in sorted(
        insights.get('ngrams', {}).get('keyword_counts', {}).items(),
        key=lambda x: x[1], reverse=True
    )[:15]
)
ngram_bigrams = "\n".join(
    f"- {item.get('ngram')} ({item.get('count')})" for item in insights.get('ngrams', {}).get('top_bigrams', [])
)
ngram_trigrams = "\n".join(
    f"- {item.get('ngram')} ({item.get('count')})" for item in insights.get('ngrams', {}).get('top_trigrams', [])
)

volume = insights.get('content_volume', {})
avg_words = volume.get('avg_words', 3000)
avg_chars = volume.get('avg_chars', 16500)

prompt = f"""
На основе следующего анализа создай структуру новой страницы с детальными рекомендациями для копирайтера:

СТАТИСТИКА ОБЪЕМА КОНТЕНТА (на основе анализа {volume.get('total_files', 'N')} статей):
- Средний объем одной статьи: ~{avg_words} слов ({avg_chars} символов)
- Рекомендуемый объем полной страницы: 4000-6000 слов (~22000-33000 символов)

СТРУКТУРА ЗАГОЛОВКОВ:
{"Заголовки отключены для этого прогона" if headings_disabled else "H2 Разделы:"}
{"" if headings_disabled else h2_sections}

{"" if headings_disabled else "H3 Подразделы:"}
{"" if headings_disabled else h3_subsections}

АНАЛИЗ СУЩНОСТЕЙ (Vertex AI):
{vertex_entities}

АНАЛИЗ СУЩНОСТЕЙ (Google NLP):
{google_entities}

ТОП СЛОВА (Word2Vec анализ):
{top_words}

КЛЮЧЕВЫЕ ФРАЗЫ (обязательно учесть в структуре):
{keywords_list}

N-ГРАММНЫЙ АНАЛИЗ:
Ключевые фразы (частоты):
{ngram_keywords}

Топ биграммы:
{ngram_bigrams}

Топ триграммы:
{ngram_trigrams}

ЗАДАЧА:
Создай детальный план контента для новой страницы в следующем формате:

# SUMMARY: [Подведение итогов]
[2-3 предложения с выводами, важность темы, профессиональный подход]

# VISUAL ELEMENTS: [Визуальные элементы]
[Описание образов, схем, диаграмм которые нужны]

# COPYWRITER NOTES: [Рекомендации копирайтеру]
[От первого лица, используя топ сущности и слова, призыв к действию]

# WORD COUNT GUIDELINES: [Рекомендации по объему]
[Подробно опиши объем для каждого раздела на основе структуры заголовков. 
Каждый H2 раздел должен быть примерно 600-1000 слов.
Каждый H3 подраздел примерно 150-300 слов.
Всего минимум {int(avg_words * 1.2)} слов, оптимально 4000-6000 слов для полной страницы.]

# ENTITY CONNECTIONS: [Связи сущностей]
[Связи между ключевыми сущностями с указанием релевантности]

# FAQ SECTION: [Часто задаваемые вопросы]
[17-20 вопросов которые интересуют аудиторию, основанные на структуре и сущностях]

# ANSWER GUIDELINES: [Рекомендации по ответам]
[40-60 слов каждый ответ, от первого лица, с использованием сущностей для консистентности]

Используй ТОП сущности, слова, ключевые фразы и структуру (если она есть) как основу. Будь конкретным и практичным.
""".strip() + "\n"

with open('CURRENT_PROMPT.txt', 'w', encoding='utf-8') as f:
    f.write(prompt)
