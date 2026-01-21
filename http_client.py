#!/usr/bin/env python3
"""
HTTP клиент с поддержкой повторных попыток и User-Agent
"""

import requests
import time
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

class HTTPClient:
    """HTTP клиент для загрузки веб-страниц"""
    
    def __init__(self, timeout=10, retries=3):
        self.timeout = timeout
        self.retries = retries
        self.session = self._create_session()
    
    def _create_session(self):
        """Создает сессию с поддержкой повторных попыток"""
        session = requests.Session()
        
        retry_strategy = Retry(
            total=self.retries,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "OPTIONS"],
            backoff_factor=1
        )
        
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        
        # Устанавливаем User-Agent
        session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
        return session
    
    def get(self, url):
        """Загружает URL с поддержкой повторных попыток"""
        try:
            response = self.session.get(url, timeout=self.timeout)
            response.encoding = 'utf-8'
            return response
        except requests.exceptions.RequestException as e:
            print(f"  ❌ Ошибка запроса: {e}")
            return None
    
    def close(self):
        """Закрывает сессию"""
        self.session.close()
