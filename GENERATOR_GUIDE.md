# 🎯 УНИВЕРСАЛЬНЫЙ ГЕНЕРАТОР СТРУКТУРЫ КОНТЕНТА

## Быстрый старт

### Вариант 1: Использование файлов по умолчанию
```bash
python3 generate_content_structure.py
```
Результат: `CONTENT_STRUCTURE.txt`

### Вариант 2: Использование своих файлов
```bash
# Отредактировать content_config.json
vim content_config.json

# Запустить генератор
python3 generate_content_structure.py
```

---

## Что генерируется

Файл `CONTENT_STRUCTURE.txt` содержит:

### 1️⃣ SUMMARY (Подведение итогов)
- 2-3 предложения с выводами
- Важность темы
- Профессиональный подход

### 2️⃣ VISUAL ELEMENTS (Визуальные элементы)
- Описание нужных изображений
- Схемы и диаграммы
- Видеоролики

### 3️⃣ COPYWRITER NOTES (Рекомендации копирайтеру)
- От первого лица
- Использование ТОП сущностей
- Призыв к действию

### 4️⃣ WORD COUNT GUIDELINES (🆕 Рекомендации по объему)
- Средний объем статей из источников
- Рекомендуемый объем для H2 разделов (600-1000 слов)
- Рекомендуемый объем для H3 подразделов (150-300 слов)
- Общий рекомендуемый объем страницы
- Подробные рекомендации для каждого раздела

### 5️⃣ ENTITY CONNECTIONS (Связи сущностей)
- Связи между ключевыми сущностями
- Уровень релевантности
- Основано на анализе Vertex AI и Google NLP

### 6️⃣ FAQ SECTION (Часто задаваемые вопросы)
- 20 вопросов от аудитории
- На основе структуры заголовков
- Логически упорядочены

### 7️⃣ ANSWER GUIDELINES (Рекомендации по ответам)
- 40-60 слов каждый ответ
- От первого лица
- С использованием ключевых сущностей

---

## Входные данные (4 источника)

| № | Источник | Файл |
|----|----------|------|
| 1️⃣ | Заголовки H1-H4 | `all_headings.json` |
| 2️⃣ | Vertex AI сущности | `vertex_ai_entities.json` |
| 3️⃣ | Google NLP сущности | `google_nlp_entities_analysis.json` |
| 4️⃣ | Word2Vec анализ | `WORD2VEC_ANALYSIS_REPORT.txt` |

---

## 📊 Статистика объема контента

Система автоматически анализирует объем контента из исходных файлов:

- **Средний объем одной статьи:** на основе среднего количества символов
- **Среднее количество слов:** рассчитывается как символы ÷ 5.5
- **Рекомендуемый объем полной страницы:** 4000-6000 слов (~22000-33000 символов)
- **Объем по разделам:**
  - H2 разделы: 600-1000 слов каждый
  - H3 подразделы: 150-300 слов каждый

---

## Конфигурационный файл

`content_config.json`:
```json
{
  "headings_file": "all_headings.json",
  "vertex_ai_file": "vertex_ai_entities.json",
  "google_nlp_file": "google_nlp_entities_analysis.json",
  "word2vec_file": "WORD2VEC_ANALYSIS_REPORT.txt",
  "output_file": "CONTENT_STRUCTURE.txt"
}
```

**Просто измените пути на свои файлы!**

---

## Примеры использования

### Пример 1: Стандартное использование
```bash
# Все файлы есть, используем по умолчанию
python3 generate_content_structure.py
# Результат → CONTENT_STRUCTURE.txt
```

### Пример 2: Свои файлы
```bash
# content_config.json:
{
  "headings_file": "my_headings.json",
  "vertex_ai_file": "my_entities_v1.json",
  "google_nlp_file": "my_entities_v2.json",
  "word2vec_file": "my_words.txt",
  "output_file": "MY_PLAN.txt"
}

python3 generate_content_structure.py
# Результат → MY_PLAN.txt
```

### Пример 3: Просмотр результата
```bash
cat CONTENT_STRUCTURE.txt
# или
cat CONTENT_STRUCTURE.txt | less
```

---

## Алгоритм работы

```
1. Загрузка конфиг файла (content_config.json)
   ↓
2. Загрузка 4 источников данных
   - all_headings.json (структура)
   - vertex_ai_entities.json (сущности+тональность)
   - google_nlp_entities_analysis.json (сущности+салиентность)
   - WORD2VEC_ANALYSIS_REPORT.txt (ТОП слова)
   ↓
3. Извлечение insights из каждого источника
   - H2/H3 разделы из заголовков
   - ТОП-15 сущностей из Vertex AI
   - ТОП-15 сущностей из Google NLP
   - ТОП-10 слов из Word2Vec
   ↓
4. Передача в Vertex AI (Gemini 2.0)
   ↓
5. Генерация структуры контента в формате:
   - Summary + Visual Elements
   - Copywriter Notes + Entity Connections
   - FAQ (20 вопросов) + Answer Guidelines
   ↓
6. Сохранение в output_file
```

---

## Интеграция в pipeline

```bash
# 1. Парсинг сайтов + Анализ
python3 parse_clean_improved.py
python3 analyze_texts.py
python3 analyze_entities_google_api.py
python3 extract_entities_vertex.py

# 2. Генерация контента
python3 generate_page_structure.py      # Структура страницы
python3 generate_content_structure.py   # Полный план контента ← ВЫ ЗДЕСЬ

# 3. Результат в CONTENT_STRUCTURE.txt
```

---

## Универсальность

✅ Система универсальна для **любых данных**:
- Измените пути в `content_config.json`
- Запустите `python3 generate_content_structure.py`
- Получите готовый план контента

**Работает с:**
- Разными темами (лазерная сварка, медь, SEO и т.д.)
- Разными языками
- Разными объемами данных
- Разными форматами отчетов
