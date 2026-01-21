#!/usr/bin/env python3
"""
Универсальная система генерации структуры контента на основе 6 источников:
1. Структура заголовков (H1, H2, H3)
2. Анализ сущностей от Vertex AI
3. Анализ сущностей от Google NLP
4. Анализ слов (Word2Vec)
5. Список ключевых фраз
6. N-граммный анализ
"""

import json
import os
import re
from pathlib import Path
import vertexai
from vertexai.generative_models import GenerativeModel

# --- НАСТРОЙКИ ---
PROJECT_ID = "elite-magpie-484909-t6"
LOCATION = "us-central1"

os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "key.json"

class ContentStructureGenerator:
    """Генератор структуры контента на основе 4 отчетов"""
    
    def __init__(self, config):
        """
        Args:
            config: dict с путями к файлам
            {
                'headings_file': 'all_headings.json',
                'vertex_ai_file': 'vertex_ai_entities.json',
                'google_nlp_file': 'google_nlp_entities_analysis.json',
                'word2vec_file': 'WORD2VEC_ANALYSIS_REPORT.txt',
                'keywords_file': 'keywords.txt',
                'ngram_file': 'ngram_analysis.json',
                'output_file': 'CONTENT_STRUCTURE.txt'
            }
        """
        self.config = config
        self.headings_data = None
        self.vertex_ai_data = None
        self.google_nlp_data = None
        self.word2vec_data = None
        self.keywords_data = None
        self.ngram_data = None
        
    def load_reports(self):
        """Загружает все 4 отчета"""
        print("📂 Загрузка отчетов...")
        
        # 1. Заголовки
        headings_file = self.config.get('headings_file')
        if headings_file and os.path.exists(headings_file):
            with open(headings_file, 'r', encoding='utf-8') as f:
                self.headings_data = json.load(f)
            print(f"  ✅ Заголовки: {headings_file}")
        else:
            print("  ⚪ Заголовки: отключены")
        
        # 2. Vertex AI
        if os.path.exists(self.config['vertex_ai_file']):
            with open(self.config['vertex_ai_file'], 'r', encoding='utf-8') as f:
                self.vertex_ai_data = json.load(f)
            print(f"  ✅ Vertex AI: {self.config['vertex_ai_file']}")
        
        # 3. Google NLP
        if os.path.exists(self.config['google_nlp_file']):
            with open(self.config['google_nlp_file'], 'r', encoding='utf-8') as f:
                self.google_nlp_data = json.load(f)
            print(f"  ✅ Google NLP: {self.config['google_nlp_file']}")
        
        # 4. Word2Vec
        if os.path.exists(self.config['word2vec_file']):
            with open(self.config['word2vec_file'], 'r', encoding='utf-8') as f:
                self.word2vec_data = f.read()
            print(f"  ✅ Word2Vec: {self.config['word2vec_file']}")

        # 5. Ключевые фразы
        keywords_file = self.config.get('keywords_file')
        if keywords_file and os.path.exists(keywords_file):
            with open(keywords_file, 'r', encoding='utf-8') as f:
                self.keywords_data = [line.strip() for line in f if line.strip()]
            print(f"  ✅ Ключевые фразы: {keywords_file}")

        # 6. N-граммы
        ngram_file = self.config.get('ngram_file')
        if ngram_file and os.path.exists(ngram_file):
            with open(ngram_file, 'r', encoding='utf-8') as f:
                self.ngram_data = json.load(f)
            print(f"  ✅ N-граммы: {ngram_file}")
        
        return any([
            self.headings_data is not None,
            self.vertex_ai_data is not None,
            self.google_nlp_data is not None,
            self.word2vec_data is not None,
            self.keywords_data is not None,
            self.ngram_data is not None
        ])
    
    def extract_key_insights(self):
        """Извлекает ключевую информацию из всех отчетов"""
        insights = {}

        # От заголовков
        if self.headings_data:
            h2_all = [h for hd in self.headings_data.values() for h in hd.get('h2', [])]
            h3_all = [h for hd in self.headings_data.values() for h in hd.get('h3', [])]
            insights['structure'] = {
                'h2_sections': list(dict.fromkeys(h2_all))[:10],
                'h3_subsections': list(dict.fromkeys(h3_all))[:15]
            }

        # Расчет среднего объема контента
        total_chars = 0
        total_files = 0
        parsed_dir = 'parsed_texts_clean'
        if os.path.exists(parsed_dir):
            for file in os.listdir(parsed_dir):
                filepath = os.path.join(parsed_dir, file)
                if os.path.isfile(filepath):
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()
                        total_chars += len(content)
                        total_files += 1

        avg_chars = int(total_chars / total_files) if total_files > 0 else 3000
        avg_words = int(avg_chars / 5.5)  # Примерно 5.5 символов на слово

        insights['content_volume'] = {
            'avg_chars': avg_chars,
            'avg_words': avg_words,
            'total_files': total_files,
            'total_chars': total_chars
        }

        # От Vertex AI
        if self.vertex_ai_data:
            entities = self.vertex_ai_data.get('entities', [])
            if not entities:
                entities = list(self.vertex_ai_data.get('all_entities', {}).values())
            top_entities = sorted(entities, key=lambda x: x.get('mentions', 0), reverse=True)[:15]
            insights['vertex_ai_entities'] = [
                {'name': e.get('name', ''), 'type': e.get('type', 'UNKNOWN'), 'mentions': e.get('mentions', 0)}
                for e in top_entities
            ]

        # От Google NLP
        if self.google_nlp_data:
            entities = self.google_nlp_data.get('top_entities', [])
            cleaned = []
            for e in entities:
                name = e.get('name', e) if isinstance(e, dict) else e
                if not isinstance(name, str):
                    continue
                if re.search(r'[а-яА-Яa-zA-Z]', name):
                    cleaned.append(name.strip())
            insights['google_nlp_entities'] = cleaned[:15]

        # От Word2Vec (парсим топ слова)
        if self.word2vec_data:
            top_words = re.findall(r'(\d+\.\s+\**\w+\*\*.*?\((\d+)\))', self.word2vec_data)
            insights['top_words'] = [w[0] for w in top_words[:20]]

        # Ключевые фразы
        if self.keywords_data:
            insights['keywords'] = list(dict.fromkeys(self.keywords_data))

        # N-граммы
        if self.ngram_data:
            insights['ngrams'] = {
                'keyword_counts': self.ngram_data.get('keywords', {}),
                'top_bigrams': self.ngram_data.get('top_bigrams', [])[:15],
                'top_trigrams': self.ngram_data.get('top_trigrams', [])[:15]
            }

        return insights
    
    def generate_content_structure(self, insights):
        """Генерирует структуру контента с помощью Gemini"""
        
        # Подготавливаем промт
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
        
        # Информация об объеме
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
        """
        
        # Инициализируем Vertex AI
        vertexai.init(project=PROJECT_ID, location=LOCATION)
        model = GenerativeModel("gemini-2.0-flash-001")
        
        print("🤖 Генерация структуры контента с помощью Gemini...")
        response = model.generate_content(prompt)
        
        return response.text
    
    def save_structure(self, structure_content):
        """Сохраняет структуру в файл"""
        output_file = self.config.get('output_file', 'CONTENT_STRUCTURE.txt')
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(structure_content)
        print(f"✅ Структура сохранена в: {output_file}")
    
    def generate(self):
        """Главный метод - полный цикл генерации"""
        print("=" * 70)
        print("🎯 ГЕНЕРАТОР СТРУКТУРЫ КОНТЕНТА")
        print("=" * 70)
        
        # Загружаем отчеты
        if not self.load_reports():
            print("❌ Ошибка: не найдены необходимые файлы!")
            return False
        
        # Извлекаем insights
        print("\n📊 Извлечение insights из отчетов...")
        insights = self.extract_key_insights()
        print(f"  ✅ Найдено {len(insights)} источников данных")
        
        # Генерируем структуру
        print("\n🎨 Генерация структуры контента...")
        structure = self.generate_content_structure(insights)
        
        # Сохраняем
        print("\n💾 Сохранение результатов...")
        self.save_structure(structure)
        
        print("\n" + "=" * 70)
        print("✨ ГОТОВО!")
        print("=" * 70)
        
        return True


def main():
    """Главная функция"""
    
    # Конфигурация по умолчанию
    default_config = {
        'headings_file': 'all_headings.json',
        'vertex_ai_file': 'vertex_ai_entities.json',
        'google_nlp_file': 'google_nlp_entities_analysis.json',
        'word2vec_file': 'WORD2VEC_ANALYSIS_REPORT.txt',
        'keywords_file': 'keywords.txt',
        'ngram_file': 'ngram_analysis.json',
        'output_file': 'CONTENT_STRUCTURE.txt'
    }
    
    # Проверяем конфиг
    config_file = 'content_config.json'
    if os.path.exists(config_file):
        with open(config_file, 'r', encoding='utf-8') as f:
            config = json.load(f)
        print(f"📝 Используется конфиг: {config_file}")
    else:
        config = default_config
        print("📝 Используется конфиг по умолчанию")
        # Сохраняем для следующего раза
        with open(config_file, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        print(f"   Создан файл: {config_file}")
    
    # Генерируем структуру
    generator = ContentStructureGenerator(config)
    generator.generate()


if __name__ == '__main__':
    main()
