# Базовая связка (зафиксирована)

Основная связка для текущего проекта:

- Источники: urls.txt
- Ключевые фразы: keywords.txt
- N-граммный анализ: ngram_analysis.json / NGRAM_ANALYSIS_REPORT.txt
- Заголовки: отключены (headings_file = null)
- Генерация структуры: CONTENT_STRUCTURE.txt

Пайплайн:
1) parse_clean_improved.py --no-headings
2) analyze_texts.py
3) analyze_ngrams.py
4) analyze_entities_google_api.py
5) extract_entities_vertex.py
6) generate_content_structure.py
7) generate_word2vec_report.py
8) generate_google_nlp_report.py
9) show_important_entities.py
10) generate_combined_report.py
