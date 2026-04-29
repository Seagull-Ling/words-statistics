# -*- coding: utf-8 -*-
"""
数据缓存模块 - 预先加载和缓存所有数据
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.word_processor import (
    load_all_exam_data,
    load_dagang_words,
    load_basic_words,
    calculate_words_not_in_past,
    calculate_repetition,
    calculate_chaogang,
    classify_words_by_category,
    get_all_time_words,
    get_word_frequency_distribution
)

class DataCache:
    _instance = None
    _initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        print("正在初始化数据缓存...")
        
        self.years, self.eywords, self.eywords_freq, self.eywords_volume = load_all_exam_data()
        
        self.dagang_words = load_dagang_words()
        self.basic_words = load_basic_words()
        
        self.words_not_in_past = calculate_words_not_in_past(self.eywords, self.eywords_volume)
        
        self.es, self.esr1, self.esr2, self.esr3 = calculate_repetition(self.eywords, self.eywords_volume)
        
        self.notindagang, self.pnotindagang, self.chaogangword_freq = calculate_chaogang(
            self.eywords, self.eywords_volume, self.dagang_words, self.basic_words
        )
        
        self.yearly_classification, self.high_freq_words = classify_words_by_category(
            self.eywords_freq, self.dagang_words, self.basic_words
        )
        
        self.all_time_words = get_all_time_words(self.eywords)
        
        self.sorted_freq, self.total_freq = get_word_frequency_distribution(self.eywords_freq)
        
        self._initialized = True
        print("数据缓存初始化完成!")
    
    def get_years_range(self, start_year: int = None, end_year: int = None):
        """
        获取指定年份范围的数据索引
        """
        if start_year is None:
            start_year = self.years[0]
        if end_year is None:
            end_year = self.years[-1]
        
        start_idx = max(0, self.years.index(start_year) if start_year in self.years else 0)
        end_idx = min(len(self.years) - 1, self.years.index(end_year) if end_year in self.years else len(self.years) - 1)
        
        return start_idx, end_idx
    
    def filter_data_by_years(self, data: list, start_year: int = None, end_year: int = None):
        """
        根据年份范围过滤数据
        """
        start_idx, end_idx = self.get_years_range(start_year, end_year)
        return data[start_idx:end_idx + 1]
    
    def filter_years_by_range(self, start_year: int = None, end_year: int = None):
        """
        获取指定范围的年份列表
        """
        return self.filter_data_by_years(self.years, start_year, end_year)


data_cache = DataCache()
