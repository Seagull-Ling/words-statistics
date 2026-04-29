# -*- coding: utf-8 -*-
import re
import os

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')

otherwordlist = []

def simplify_word_legacy(word):
    """
    简化词形 - 使用简单的规则，避免依赖en库
    """
    word = word.lower().strip()
    
    if len(word) <= 2:
        return word
    
    suffix_rules = [
        ('ies', 'y'),
        ('es', 'e'),
        ('ed', ''),
        ('ing', ''),
        ('s', ''),
        ('er', ''),
        ('est', ''),
        ('ly', ''),
        ('ment', ''),
        ('ness', ''),
        ('able', ''),
        ('ible', ''),
        ('ful', ''),
        ('less', ''),
        ('ous', ''),
        ('ic', ''),
        ('al', ''),
        ('ive', ''),
        ('tion', ''),
        ('sion', ''),
    ]
    
    for suffix, replacement in suffix_rules:
        if word.endswith(suffix):
            if len(word) - len(suffix) > 2:
                return word[:-len(suffix)] + replacement
    
    return word

simplify_word = simplify_word_legacy

try:
    import nltk
    from nltk.stem import WordNetLemmatizer
    from nltk.corpus import wordnet
    
    nltk_available = False
    try:
        nltk.data.find('corpora/wordnet')
        nltk.data.find('corpora/wordnet_ic')
        nltk.data.find('taggers/averaged_perceptron_tagger')
        nltk_available = True
    except LookupError:
        try:
            nltk.download('wordnet', quiet=True)
            nltk.download('averaged_perceptron_tagger', quiet=True)
            nltk_available = True
        except:
            pass
    
    if nltk_available:
        lemmatizer = WordNetLemmatizer()
        
        def get_wordnet_pos(tag):
            if tag.startswith('J'):
                return wordnet.ADJ
            elif tag.startswith('V'):
                return wordnet.VERB
            elif tag.startswith('N'):
                return wordnet.NOUN
            elif tag.startswith('R'):
                return wordnet.ADV
            else:
                return wordnet.NOUN
        
        def simplify_word_nltk(word):
            try:
                word = word.lower().strip()
                if len(word) <= 2:
                    return word
                
                tag = nltk.pos_tag([word])[0][1]
                wn_tag = get_wordnet_pos(tag)
                lemma = lemmatizer.lemmatize(word, pos=wn_tag)
                return lemma
            except:
                return simplify_word_legacy(word)
        
        simplify_word = simplify_word_nltk
            
except ImportError:
    simplify_word = simplify_word_legacy


def load_words_from_file(filepath):
    """
    从文件加载词汇并进行词形还原
    """
    words = []
    try:
        with open(filepath, 'r', encoding='gbk', errors='ignore') as f:
            for line in f:
                words_list = re.split(r"[^A-Za-z]", line)
                for word in words_list:
                    if word and len(word) > 1:
                        if word[-1].islower():
                            words.append(simplify_word(word.lower()))
    except Exception as e:
        print(f"Error reading file {filepath}: {e}")
    return words


def load_words_freq_from_file(filepath):
    """
    从文件加载词汇频率
    """
    words = load_words_from_file(filepath)
    freq = {}
    for word in words:
        freq[word] = freq.get(word, 0) + 1
    return freq


def load_dagang_words():
    """
    加载大纲词汇
    """
    filepath = os.path.join(DATA_DIR, '5495大纲词汇.txt')
    words = []
    try:
        with open(filepath, 'r', encoding='gbk', errors='ignore') as f:
            for line in f:
                word = re.split(r"[^A-Za-z]", line)[0].lower()
                if word:
                    words.append(simplify_word(word))
    except Exception as e:
        print(f"Error reading dagang words: {e}")
    return list(set(words))


def load_basic_words():
    """
    加载基础词汇
    """
    filepath = os.path.join(DATA_DIR, 'basic_words.txt')
    words = []
    try:
        with open(filepath, 'r', encoding='gbk', errors='ignore') as f:
            for line in f:
                word = re.split(r"[^A-Za-z]", line)[0].lower()
                if word:
                    words.append(simplify_word(word))
    except Exception as e:
        print(f"Error reading basic words: {e}")
    return list(set(words))


def load_all_exam_data():
    """
    加载所有历年真题数据
    返回: (年份列表, 每年词汇表, 每年词汇频率, 每年词汇数量)
    """
    years = []
    eywords = []
    eywords_freq = []
    eywords_volume = []
    
    for i in range(33):
        filepath = os.path.join(DATA_DIR, f"{i}.txt")
        freq = load_words_freq_from_file(filepath)
        unique_words = list(freq.keys())
        
        years.append(1980 + i)
        eywords.append(unique_words)
        eywords_freq.append(freq)
        eywords_volume.append(len(unique_words))
    
    return years, eywords, eywords_freq, eywords_volume


def calculate_words_not_in_past(eywords, eywords_volume):
    """
    计算历年新词（之前从未出现过的词汇）
    """
    words_not_in_past = [0] * len(eywords)
    words_not_in_past[0] = eywords_volume[0]
    
    all_past_words = set(eywords[0])
    
    for i in range(1, len(eywords)):
        new_count = 0
        for word in eywords[i]:
            if word not in all_past_words:
                new_count += 1
                all_past_words.add(word)
        words_not_in_past[i] = new_count
    
    return words_not_in_past


def calculate_repetition(eywords, eywords_volume):
    """
    计算相邻年份的重复率
    """
    n = len(eywords)
    es = []
    esr1 = []
    esr2 = []
    esr3 = []
    
    for i in range(n - 1):
        common = len(set(eywords[i]) & set(eywords[i + 1]))
        es.append(common)
        esr1.append(common * 2.0 / (eywords_volume[i] + eywords_volume[i + 1]))
        esr2.append(common / float(eywords_volume[i + 1]))
        esr3.append(common / float(eywords_volume[i]))
    
    return es, esr1, esr2, esr3


def calculate_chaogang(eywords, eywords_volume, dagang_words, basic_words):
    """
    计算超纲词汇
    """
    n = len(eywords)
    notindagang = [0] * n
    chaogangword_freq = {}
    
    for j in range(n):
        for word in eywords[j]:
            if word not in dagang_words and word not in basic_words:
                chaogangword_freq[word] = chaogangword_freq.get(word, 0) + 1
    
    for j in range(n):
        count = 0
        for word in eywords[j]:
            if word not in dagang_words and word not in basic_words:
                if chaogangword_freq.get(word, 0) <= 2:
                    count += 1
        notindagang[j] = count
    
    pnotindagang = [notindagang[i] / float(eywords_volume[i]) for i in range(n)]
    
    return notindagang, pnotindagang, chaogangword_freq


def classify_words_by_category(eywords_freq, dagang_words, basic_words, high_freq_threshold=5):
    """
    多维度词汇分类
    返回每年的: 基础词汇、高频词汇、大纲词汇、超纲词汇
    """
    all_words_freq = {}
    for freq in eywords_freq:
        for word, count in freq.items():
            all_words_freq[word] = all_words_freq.get(word, 0) + count
    
    high_freq_words = set([w for w, c in all_words_freq.items() if c >= high_freq_threshold])
    
    yearly_classification = []
    for freq in eywords_freq:
        classification = {
            'basic': 0,
            'high_freq': 0,
            'dagang': 0,
            'chaogang': 0,
            'basic_words': [],
            'high_freq_words': [],
            'dagang_words': [],
            'chaogang_words': []
        }
        
        for word in freq.keys():
            if word in basic_words:
                classification['basic'] += 1
                classification['basic_words'].append(word)
            elif word in high_freq_words:
                classification['high_freq'] += 1
                classification['high_freq_words'].append(word)
            elif word in dagang_words:
                classification['dagang'] += 1
                classification['dagang_words'].append(word)
            else:
                classification['chaogang'] += 1
                classification['chaogang_words'].append(word)
        
        yearly_classification.append(classification)
    
    return yearly_classification, high_freq_words


def get_all_time_words(eywords):
    """
    获取所有年份都出现的词汇
    """
    if not eywords:
        return set()
    
    result = set(eywords[0])
    for words in eywords[1:]:
        result &= set(words)
    return result


def get_word_frequency_distribution(eywords_freq):
    """
    获取词汇出现频率分布
    """
    total_freq = {}
    for freq in eywords_freq:
        for word, count in freq.items():
            total_freq[word] = total_freq.get(word, 0) + count
    
    sorted_freq = sorted(total_freq.items(), key=lambda x: x[1], reverse=True)
    return sorted_freq, total_freq
