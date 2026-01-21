# 🔬 NLP Analysis Pipeline - Vertex AI + Google Cloud NLP

Универсальный pipeline для анализа текстовых данных с использованием:
- **Google Cloud Natural Language API** - извлечение сущностей и анализ салиентности
- **Google Vertex AI (Gemini 2.0 Flash)** - анализ сущностей с определением тональности
- **Word2Vec** - анализ частотности слов и тематических кластеров

Поддерживает динамическую подачу данных из любых источников (веб-сайты, текстовые файлы, API и т.д.)

---

## 📊 Использование

**Анализирует**: Любые текстовые данные, которые вы подадите  
**Входные данные**: Конфигурируемые источники (URLs, файлы, текст)  
**Выходные данные**: JSON, текстовые отчеты, статистика  
**Масштабируемость**: От одного документа до тысяч источников

---

## 🚀 Быстрый Старт

### Подготовка данных

Создайте `urls.txt` с источниками данных:
```
https://example.com/page1
https://example.com/page2
https://another-site.com
```

Или используйте текстовый файл `input.txt` с текстовыми данными.

### Основной Pipeline

```bash
# 1️⃣ Парсинг и подготовка данных (из URLs в urls.txt + извлечение заголовков)
python3 parse_clean_improved.py

# 2️⃣ Word2Vec анализ
python3 analyze_texts.py

# 3️⃣ Google Cloud NLP
python3 analyze_entities_google_api.py

# 4️⃣ Vertex AI анализ
python3 extract_entities_vertex.py

# 5️⃣ 🆕 Генерация структуры страницы на основе заголовков
python3 generate_page_structure.py

# 6️⃣ 🆕 НОВОЕ! Генерация полного плана контента (объединение 4 отчетов)
python3 generate_content_structure.py

# 7️⃣ Комбинированный отчет
python3 generate_combined_report.py

# 🎯 ИЛИ: Запустить все вместе
python3 run_full_pipeline.py
```

### Параметры запуска

Все скрипты поддерживают опциональные параметры:
```bash
# Использовать свой текстовый файл
python3 parse_clean_improved.py --input-file my_data.txt

# Использовать свой список URLs
python3 analyze_texts.py --urls-file my_urls.txt

# Ограничить количество сущностей в отчете
python3 extract_entities_vertex.py --limit 100

# Минимальное количество упоминаний для фильтра
python3 show_important_entities.py --min-mentions 2
```

### 🆕 Использование конфигурационного файла

Для генерации плана контента из своих файлов:

```bash
# 1. Отредактировать content_config.json с путями к вашим файлам
vim content_config.json

# 2. Запустить генератор
python3 generate_content_structure.py
```

**Пример content_config.json:**
```json
{
  "headings_file": "all_headings.json",
  "vertex_ai_file": "vertex_ai_entities.json",
  "google_nlp_file": "google_nlp_entities_analysis.json",
  "word2vec_file": "WORD2VEC_ANALYSIS_REPORT.txt",
  "output_file": "CONTENT_STRUCTURE.txt"
}
```

---

## 📁 Основные Скрипты

| Скрипт | Назначение |
|--------|-----------|
| `parse_clean_improved.py` | Парсер сайтов + извлечение заголовков H1-H4 |
| `analyze_texts.py` | Word2Vec анализ |
| `analyze_entities_google_api.py` | Google Cloud NLP |
| `extract_entities_vertex.py` | Vertex AI Gemini |
| `generate_combined_report.py` | Объединение результатов |
| `generate_word2vec_report.py` | Word2Vec отчет |
| `generate_google_nlp_report.py` | Google NLP отчет |
| `generate_page_structure.py` | 🆕 Генерация структуры страницы |
| `generate_content_structure.py` | 🆕 Генерация полного плана контента (4 отчета) |
| `show_important_entities.py` | Фильтр >1 упоминаний |
| `run_full_pipeline.py` | Полный pipeline |

---

## 📊 РЕЗУЛЬТАТЫ АНАЛИЗА

### 🏆 ТОП-10 Сущностей

| № | Сущность | Тип | Упоминаний |
|---|----------|-----|-----------|
| 1 | Лазерная сварка | CONCEPT | 139 |
| 2 | лазер | PRODUCT | 29 |
| 3 | металл | PRODUCT | 22 |
| 4 | сварка | CONCEPT | 20 |
| 5 | ручная лазерная сварка | CONCEPT | 14 |
| 6 | Алюминий | CONCEPT | 11 |
| 7 | Медь | CONCEPT | 9 |
| 8 | Москва | LOCATION | 9 |
| 9 | сталь | PRODUCT | 9 |
| 10 | Нержавеющая сталь | CONCEPT | 8 |

#---

## 📊 РЕЗУЛЬТАТЫ

### Выходные Данные

Каждый запуск генерирует:

| Файл | Содержание |
|------|-----------|
| `parsed_content.json` | Очищенный текст из источников |
| `all_headings.json` | 🆕 Все заголовки H1-H4 со всех источников |
| `parsed_headings/` | 🆕 Папка с заголовками для каждого источника |
| `word2vec_analysis.txt` | Частотный анализ слов |
| `google_nlp_entities_analysis.json` | Сущности из Google NLP API |
| `vertex_ai_entities.json` | Сущности из Vertex AI |
| `COMBINED_ANALYSIS_REPORT.txt` | Объединённый отчет |
| `IMPORTANT_ENTITIES_ONLY.txt` | Отфильтрованные сущности |
| `GENERATED_PAGE_STRUCTURE.txt` | 🆕 Рекомендуемая структура новой страницы |
| `GENERATED_PAGE_STRUCTURE.html` | 🆕 HTML структура с оглавлением |
| `CONTENT_STRUCTURE.txt` | 🆕 **Полный план контента с рекомендациями по объему** |

### Примеры Статистики

**После анализа вы получите:**
- Список всех найденных сущностей с типами
- Количество упоминаний каждой сущности
- Анализ тональности (позитивная, нейтральная, негативная)
- Распределение по категориям (PERSON, LOCATION, ORGANIZATION, PRODUCT, CONCEPT)
- Cross-validation между Google NLP и Vertex AI
- 🆕 Оптимальную иерархическую структуру новой страницы на основе заголовков

---

## 📄 Отчеты

После анализа будут созданы отчеты для ваших данных:

| Файл | Размер | Содержание |
|------|--------|-----------|
| `IMPORTANT_ENTITIES_ONLY.txt` | Переменный | Отфильтрованные сущности (>1 упоминание) |
| `ALL_ENTITIES_VERTEX_AI.txt` | Переменный | Все найденные сущности |
| `COMBINED_ANALYSIS_REPORT.txt` | Переменный | Сравнение Google NLP + Vertex AI |
| `WORD2VEC_ANALYSIS_REPORT.txt` | Переменный | Word2Vec анализ частотности |
| `GOOGLE_NLP_REPORT.txt` | Переменный | Результаты Google NLP API |

---

## 🔐 Требования

### API Ключи
- `key.json` - Google Cloud Service Account

### Зависимости
```bash
pip install google-cloud-language google-cloud-aiplatform vertexai \
            beautifulsoup4 trafilatura nltk gensim
```

---

## 💡 Ключевые Возможности

✅ Многоязычный анализ (русский, английский)  
✅ Комбинированная обработка (Google NLP + Vertex AI)  
✅ Анализ тональности  
✅ Дедупликация сущностей  
✅ Фильтрация по релевантности  
✅ JSON экспорт для BI систем  

---

---

## 💡 Примеры Использования

### Пример 1: Анализ веб-сайтов

```bash
# Создать urls.txt
cat > urls.txt << EOF
https://example.com
https://another-site.com
EOF

# Запустить полный pipeline
python3 run_full_pipeline.py
```

### Пример 2: Анализ текстовых файлов

```bash
# Создать текстовый файл с вашими данными
cat > my_articles.txt << EOF
Текст первой статьи...
Текст второй статьи...
EOF

# Использовать его как источник
python3 parse_clean_improved.py --input-file my_articles.txt
python3 extract_entities_vertex.py
```

### Пример 3: Использование результатов

```bash
# Просмотреть отфильтрованные сущности
cat IMPORTANT_ENTITIES_ONLY.txt

# Получить JSON результаты для обработки
cat vertex_ai_entities.json | jq '.entities | length'

# Сравнить результаты двух API
cat COMBINED_ANALYSIS_REPORT.txt

# Просмотреть сгенерированную структуру страницы
cat GENERATED_PAGE_STRUCTURE.txt

# Открыть HTML структуру в браузере
open GENERATED_PAGE_STRUCTURE.html
```

### Пример 4: Анализ заголовков

```bash
# Просмотреть все найденные заголовки
cat all_headings.json | jq '.

# Найти самые частые заголовки
python3 -c "import json; data=json.load(open('all_headings.json')); from collections import Counter; h2_list=[h for d in data.values() for h in d['h2']]; Counter(h2_list).most_common(10)"

# Получить HTML структуру со статистикой
cat GENERATED_PAGE_STRUCTURE.html
```

### Пример 5: 🆕 Генерация полного плана контента

```bash
# Использовать конфиг по умолчанию (если файлы стандартные)
python3 generate_content_structure.py

# Получить результат в CONTENT_STRUCTURE.txt со всеми разделами:
# - Summary (подведение итогов)
# - Visual Elements (визуальные элементы)
# - Copywriter Notes (рекомендации копирайтеру)
# - Entity Connections (связи между сущностями)
# - FAQ Section (20 вопросов)
# - Answer Guidelines (рекомендации по ответам)

cat CONTENT_STRUCTURE.txt
```

### Пример 6: Использование собственных файлов

```bash
# 1. Отредактировать content_config.json
cat > content_config.json << EOF
{
  "headings_file": "my_headings.json",
  "vertex_ai_file": "my_vertex_entities.json",
  "google_nlp_file": "my_google_entities.json",
  "word2vec_file": "my_words.txt",
  "output_file": "MY_CONTENT_PLAN.txt"
}
EOF

# 2. Запустить генератор
python3 generate_content_structure.py

# 3. Получить результат в MY_CONTENT_PLAN.txt
```

---

## 📞 Общее

**Тип проекта**: Универсальный NLP анализ текстов  
**Статус**: ✅ Готово к использованию  
**Python**: 3.10+  
**Конфигурация**: Подстраивается под любые входные данные  
**Обновлено**: 20 января 2026
