#!/usr/bin/env python3
"""
Полный pipeline анализа:
1. Парсинг текстов с сайтов
2. Word2Vec анализ
2.1 N-граммный анализ
3. Google Cloud NLP анализ
4. Google Vertex AI Gemini анализ
5. Генерация комбинированного отчета
"""

import subprocess
import sys
import os

def run_script(script_name, description):
    """Запускает скрипт и выводит результаты"""
    print("\n" + "=" * 80)
    print(f"▶️  {description}")
    print("=" * 80)
    
    try:
        result = subprocess.run(
            ['python3', script_name],
            cwd=os.path.dirname(os.path.abspath(__file__)) or '.',
            capture_output=False,
            text=True,
            timeout=600  # 10 минут максимум
        )
        
        if result.returncode == 0:
            print(f"✅ {description} - ЗАВЕРШЕНО")
            return True
        else:
            print(f"❌ {description} - ОШИБКА (код {result.returncode})")
            return False
    except subprocess.TimeoutExpired:
        print(f"⏱️  {description} - ПРЕВЫШЕНО ВРЕМЯ (600 сек)")
        return False
    except Exception as e:
        print(f"❌ {description} - ИСКЛЮЧЕНИЕ: {e}")
        return False


def main():
    print("\n" + "=" * 80)
    print("🚀 ПОЛНЫЙ PIPELINE АНАЛИЗА ТЕКСТОВ ИЗ ИНТЕРНЕТА")
    print("=" * 80)
    print("")
    print("Этапы:")
    print("  1. ✓ Парсинг текстов (parse_clean_improved.py)")
    print("  2. ✓ Word2Vec анализ (analyze_texts.py)")
    print("  2.1 ✓ N-граммный анализ (analyze_ngrams.py)")
    print("  3. ✓ Google Cloud NLP (analyze_entities_google_api.py)")
    print("  4. ✓ Google Vertex AI Gemini (extract_entities_vertex.py)")
    print("  5. → Комбинированный отчет (generate_combined_report.py)")
    print("")
    
    # Проверяем наличие необходимых файлов
    required_files = [
        'parse_clean_improved.py',
        'analyze_texts.py',
        'analyze_ngrams.py',
        'analyze_entities_google_api.py',
        'extract_entities_vertex.py',
        'generate_combined_report.py',
    ]
    
    missing_files = [f for f in required_files if not os.path.exists(f)]
    if missing_files:
        print(f"❌ Отсутствуют файлы: {', '.join(missing_files)}")
        return False
    
    print("✅ Все необходимые файлы найдены\n")
    
    # Список задач
    tasks = [
        # ('parse_clean_improved.py', '📄 ЭТАП 1: Парсинг текстов'),
        # ('analyze_texts.py', '📊 ЭТАП 2: Word2Vec анализ'),
        # ('analyze_ngrams.py', '🧩 ЭТАП 2.1: N-граммный анализ'),
        # ('analyze_entities_google_api.py', '🔍 ЭТАП 3: Google Cloud NLP'),
        ('extract_entities_vertex.py', '🤖 ЭТАП 4: Google Vertex AI (Gemini)'),
        ('generate_combined_report.py', '📝 ЭТАП 5: Комбинированный отчет'),
    ]
    
    results = []
    for script_name, description in tasks:
        success = run_script(script_name, description)
        results.append((description, success))
    
    # Итоговый отчет
    print("\n" + "=" * 80)
    print("📋 ИТОГОВЫЙ ОТЧЕТ")
    print("=" * 80)
    
    for desc, success in results:
        status = "✅" if success else "❌"
        print(f"{status} {desc}")
    
    all_success = all(success for _, success in results)
    
    print("")
    if all_success:
        print("🎉 ВСЕ ЭТАПЫ ЗАВЕРШЕНЫ УСПЕШНО!")
        print("")
        print("📁 Результаты сохранены в:")
        print("  • parsed_texts_clean/           - спарсенные тексты")
        print("  • word_level_results.json       - Word2Vec анализ")
        print("  • google_nlp_entities_analysis.json - Google NLP")
        print("  • vertex_ai_entities.json       - Vertex AI Gemini")
        print("  • COMBINED_ANALYSIS_REPORT.txt  - Комбинированный отчет")
        print("  • WORD2VEC_ANALYSIS_REPORT.txt  - Word2Vec отчет")
        print("  • GOOGLE_NLP_REPORT.txt         - Google NLP отчет")
    else:
        print("❌ НЕКОТОРЫЕ ЭТАПЫ НЕ ЗАВЕРШЕНЫ")
    
    print("=" * 80)
    
    return all_success


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
