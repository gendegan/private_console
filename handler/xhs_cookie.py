# -*- coding: utf-8 -*-
"""
@Author: HuangWenBin
@Date: 2025-12-03 16:58:47
@LastEditTime: 2025-12-03 16:59:09
@LastEditors: HuangWenBin
@Description: 
"""
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import schedule
import requests
import json
import time
from datetime import datetime
import re
import os
from urllib.parse import urlparse

class XHSCookieManager:
    def __init__(self, headless=False):
        """
        初始化小红书Cookie管理器
        
        Args:
            headless: 是否使用无头模式
        """
        self.driver = None
        self.cookie_file = 'xhs_cookies.json'
        self.session_cookies = {}
        self.setup_driver(headless)
        
    def setup_driver(self, headless):
        """配置Chrome Driver"""
        chrome_options = Options()
        
        if headless:
            chrome_options.add_argument('--headless')
        
        # 防检测设置
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        # 基础设置
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        
        # 添加其他有用的参数
        chrome_options.add_argument('--lang=zh-CN')
        chrome_options.add_argument('--disable-web-security')
        chrome_options.add_argument('--allow-running-insecure-content')
        
        # 初始化driver
        self.driver = webdriver.Chrome(options=chrome_options)
        
        # 执行JavaScript绕过webdriver检测
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    def parse_cookie_string(self, cookie_str):
        """
        解析从浏览器复制的Cookie字符串
        
        Args:
            cookie_str: 格式如 "name1=value1; name2=value2; ..."
        
        Returns:
            list: 字典格式的Cookie列表
        """
        cookies = []
        domain = '.xiaohongshu.com'
        
        for item in cookie_str.split(';'):
            item = item.strip()
            if not item or '=' not in item:
                continue
                
            name, value = item.split('=', 1)
            
            # 创建Cookie字典
            cookie_dict = {
                'name': name.strip(),
                'value': value.strip(),
                'domain': domain,
                'path': '/',
                'secure': name in ['xhsTrackerId', 'a1'],  # 根据实际情况调整
                'httpOnly': False,
                'expiry': int(time.time()) + 86400  # 24小时过期
            }
            cookies.append(cookie_dict)
        
        print(f"解析到 {len(cookies)} 个Cookie")
        return cookies
    