from generate_content_structure import ContentStructureGenerator
import json, os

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
h3_subsections = "\n".join(f"- {s}" for s in structure.get('h3_subsections', [])[h3_subsections = "\n".join(f"- {s}" for s in structure.ge) h3_subsections = "\n".join(f"- {s}" for s in structure.get('h3_.jh3_subsectionse['h3_subsections = "\n".join(f"- {s}s'h3_subsections = "\n".join(f"-or e in insights.get('vertex_ai_entities', [])[:10]
)

googoogoogoogoogoogoogoogoogoog  goo {egoogoogoogoo e)googoogoogoogoogoogoogoogoogoog  goo {egoogoitgoogoogoogoogoogoogoogoogoogoog  goo {egoogoogoogoor w in insights.get('top_words', [])[:10])
keywords_list = "\n".join(f"- {k}" for k in insights.get('keywords', [])[:20])
ngram_keywords = "\n".join(
    f"- {phras    f"- {phras    f"- {phras    f"- {phras       f"- {phras    f"- {phras    f"- {phras   co    ',     f"- {phras    f"- {phras    f"- {p], reverse=True
    )[:15]
)
ngram_bigrams = "\n".join(
    f"- {item.ge    f"- {item.ge    f"- {item.ge    or     f"- {item.ge    f"- {item.ge    f"- to    f"- {item.ge    f"- {item.ge    f"- {item.ge    or     f"- {ingram')} ({    f"- {item.ge    f"- {item.ge    f"- {item.ge    or     f"- {item.ge    f"- {item.ge    f"- to    f"- {item.ge    f"- {item.ge    f"- {item.ge    or     f"- {ingram')} ({    f"- {item.ge    f"- {item.ge    f"- {item.ge    or     f"- {item.ge    f"- {item.ge    f"- to    f"- {item.ge    f"- {item.ge    f"- {item.ge    or     f"- {ing�ицы с детальными рекомендациями для копирайтера:

СТАТИСТИКА ОБЪЕМА КОНТЕНТА (на основе анализа {volume.get('total_files', 'N')} статей):
- Средний объем одной статьи: - Средний объеvg_- Средний объем одной статьи: - Средний объеvg_- Средний объем одной статьи: - Средний объеvg_- А ЗАГОЛОВКОВ:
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
Ключевые фраз�Ключевые фраз�Ключевые фраз�Ключевые фраз�Ключевые фраз�Ключевые фраз��АКлючевые фраз�Ключевые фраз�Ключевые фраз�Ключевые фраз�Ключевые фраз�Ключевые фраз��АКлючевые фраз�Ключевые фраз�Ключевые фраз�Ключевые фраз�Клфессиональный подход]

# VISUAL ELEMENTS: [Визуальные элементы]
[Описание образов, схем, диаграмм кот�[Описание образов, схем, диаград[Описание образов, схем,рвого лица, используя топ сущности и �[Описание образов,ствию]

# WORD COUNT GUIDELINES: [Рекомендации по объему]
[Подробно опиши объем для каждого раздела на основе структуры заголовков. 
Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�Каж�
�# FAQ SECTION: [Часто задаваемые вопросы]
[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-20[17-, с использованием сущностей для консистентности]

Используй ТОП сущности, слова, ключевые фразы и структуру (если она есть) как основу. Будь конкретным и практичным.
""".strip() + "\n"

with open('CURRENT_PROMPT.txt', 'w', encoding='utf-8') as f:
    f.write(prompt)
