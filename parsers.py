#!/usr/bin/env python3
"""
Парсинг веб-страниц с помощью trafilatura и BeautifulSoup4
Автоматический выбор лучшего парсера для каждой страницы
"""

import trafilatura
from bs4 import BeautifulSoup
import re
from pymorphy3 import MorphAnalyzer
import nltk
from nltk.tokenize import word_tokenize

class ContentParser:
    """Парсер контента с приоритизацией trafilatura"""
    
    # Инициализируем анализатор морфологии один раз для всего класса
    _morph_analyzer = None
    
    @classmethod
    def get_morph_analyzer(cls):
        """Получить или инициализировать анализатор морфологии"""
        if cls._morph_analyzer is None:
            cls._morph_analyzer = MorphAnalyzer()
        return cls._morph_analyzer
    
    @staticmethod
    def parse_with_trafilatura(html_content, url=None):
        """
        Парсит HTML с trafilatura (лучше всего для новостей и статей)
        
        Args:
            html_content: HTML контент
            url: URL для улучшения парсинга
            
        Returns:
            Очищенный текст или None
        """
        try:
            # Используем trafilatura с полным извлечением
            content = trafilatura.extract(
                html_content,
                url=url,
                include_comments=False,
                favor_precision=True,
                exclude_elements=['script', 'style', 'nav', 'footer']
            )
            
            if content and len(content) > 50:
                return content
        except Exception as e:
            print(f"   ⚠️ trafilatura ошибка: {str(e)[:50]}")
        
        return None
    
    @staticmethod
    def parse_with_beautifulsoup(html_content):
        """
        Парсит HTML с BeautifulSoup4 (резервный метод)
        
        Args:
            html_content: HTML контент
            
        Returns:
            Очищенный текст
        """
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Удаляем скрипты и стили
            for tag in soup(['script', 'style', 'nav', 'footer', 'noscript', 'meta']):
                tag.decompose()
            
            # Извлекаем текст из семантических тегов
            text_parts = []
            for element in soup.find_all(['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 
                                         'li', 'td', 'div', 'span', 'article', 'section']):
                text = element.get_text(strip=True)
                if text and len(text) > 5:  # минимум 5 символов
                    text_parts.append(text)
            
            # Объединяем текст
            full_text = ' '.join(text_parts)
            
            # Очистка текста
            full_text = re.sub(r'\s+', ' ', full_text)  # множественные пробелы
            full_text = re.sub(r'[^\w\s\-а-яёА-ЯЁ.,!?;:]', ' ', full_text)
            
            return full_text.strip() if full_text else None
            
        except Exception as e:
            print(f"   ⚠️ BeautifulSoup ошибка: {str(e)[:50]}")
            return None
    
    @staticmethod
    def parse(html_content, url=None, method='auto'):
        """
        Парсит HTML контент с выбором лучшего метода
        
        Args:
            html_content: HTML контент страницы
            url: URL страницы (помогает trafilatura)
            method: 'auto', 'trafilatura', 'beautifulsoup'
            
        Returns:
            Очищенный текст или пустая строка
        """
        
        if not html_content:
            return ""
        
        # Проверяем кодировку
        if isinstance(html_content, bytes):
            try:
                html_content = html_content.decode('utf-8', errors='replace')
            except:
                return ""
        
        result = None
        
        # Попробуем trafilatura
        if method in ['auto', 'trafilatura']:
            result = ContentParser.parse_with_trafilatura(html_content, url)
            if result:
                return result
        
        # Резервный метод - BeautifulSoup
        if method in ['auto', 'beautifulsoup']:
            result = ContentParser.parse_with_beautifulsoup(html_content)
            if result:
                return result
        
        return ""
    
    @staticmethod
    def split_into_sentences(text, min_words=3):
        """
        Разбивает текст на предложения
        
        Args:
            text: Исходный текст
            min_words: Минимальное количество слов в предложении
            
        Returns:
            Список предложений
        """
        if not text or len(text) < 20:
            return []
        
        # Разбиваем по точкам, вопросам, восклицаниям
        sentences = re.split(r'[.!?;]+', text)
        
        result = []
        for sentence in sentences:
            sentence = sentence.strip()
            sentence = re.sub(r'\s+', ' ', sentence)
            
            words = sentence.split()
            if len(words) >= min_words and len(sentence) > 10:
                result.append(sentence)
        
        return result
    
    @staticmethod
    def lemmatize_word(word):
        """
        Приводит слово к нормальной форме (лемме)
        
        Args:
            word: Слово для лемматизации
            
        Returns:
            Лемма слова или оригинальное слово если ошибка
        """
        try:
            # Приводим к нижнему регистру
            word_lower = word.lower()
            
            # Используем pymorphy3 для анализа
            morph = ContentParser.get_morph_analyzer()
            parsed = morph.parse(word_lower)[0]
            
            # Возвращаем нормальную форму
            normal_form = parsed.normal_form
            return normal_form if normal_form else word_lower
            
        except Exception as e:
            # Если ошибка, возвращаем оригинальное слово в нижнем регистре
            return word.lower()
    
    @staticmethod
    def lemmatize_text(text):
        """
        Лемматизирует весь текст - приводит все слова к базовым формам
        
        Алгоритм:
        1. Разбиваем текст на слова
        2. Для каждого слова ищем лемму через pymorphy3
        3. Возвращаем текст с леммами вместо оригинальных слов
        
        Args:
            text: Исходный текст (могут быть разные формы слов)
            
        Returns:
            Текст с леммами (нормализованными словами)
            
        Example:
            Input:  "Ипотеки для военных документов требуются"
            Output: "ипотека для военный документ требоваться"
        """
        if not text or len(text) < 5:
            return text
        
        try:
            # Приводим к нижнему регистру
            text = text.lower()
            
            # Разбиваем на слова, сохраняя пунктуацию
            words = re.findall(r'\b\w+(?:[ёё]\w*)*\b|\W+', text)
            
            morph = ContentParser.get_morph_analyzer()
            lemmatized_words = []
            
            for word in words:
                # Пропускаем пунктуацию и пробелы
                if not re.match(r'\w', word):
                    lemmatized_words.append(word)
                else:
                    # Парсим слово и берем нормальную форму
                    try:
                        parsed = morph.parse(word)[0]
                        lemma = parsed.normal_form
                        lemmatized_words.append(lemma if lemma else word)
                    except:
                        lemmatized_words.append(word)
            
            # Объединяем обратно в текст
            result = ''.join(lemmatized_words)
            
            # Очищаем лишние пробелы
            result = re.sub(r'\s+', ' ', result).strip()
            
            return result
            
        except Exception as e:
            print(f"   ⚠️ Ошибка лемматизации: {str(e)[:50]}")
            return text
