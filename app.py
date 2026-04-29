# -*- coding: utf-8 -*-
import os
import sys
import json
from flask import Flask, render_template, jsonify, request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.data_cache import data_cache
from core.advanced_analysis import (
    predict_with_models,
    analyze_frequency_distribution,
    analyze_trend
)
import numpy as np

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/years')
def get_years():
    return jsonify({
        'years': data_cache.years,
        'start_year': data_cache.years[0],
        'end_year': data_cache.years[-1]
    })

@app.route('/api/yearly-words')
def get_yearly_words():
    start_year = request.args.get('start_year', type=int, default=None)
    end_year = request.args.get('end_year', type=int, default=None)
    
    filtered_years = data_cache.filter_years_by_range(start_year, end_year)
    filtered_volumes = data_cache.filter_data_by_years(data_cache.eywords_volume, start_year, end_year)
    
    trend = analyze_trend(np.array(filtered_years), np.array(filtered_volumes))
    
    return jsonify({
        'years': filtered_years,
        'volumes': filtered_volumes,
        'trend_analysis': trend,
        'min_volume': min(filtered_volumes),
        'max_volume': max(filtered_volumes),
        'avg_volume': sum(filtered_volumes) / len(filtered_volumes)
    })

@app.route('/api/new-words')
def get_new_words():
    start_year = request.args.get('start_year', type=int, default=None)
    end_year = request.args.get('end_year', type=int, default=None)
    
    filtered_years = data_cache.filter_years_by_range(start_year, end_year)
    filtered_new_words = data_cache.filter_data_by_years(data_cache.words_not_in_past, start_year, end_year)
    
    trend = analyze_trend(np.array(filtered_years), np.array(filtered_new_words))
    
    return jsonify({
        'years': filtered_years,
        'new_words': filtered_new_words,
        'trend_analysis': trend,
        'total_new_words': sum(filtered_new_words),
        'max_new_words_year': filtered_years[filtered_new_words.index(max(filtered_new_words))]
    })

@app.route('/api/repetition')
def get_repetition():
    start_year = request.args.get('start_year', type=int, default=None)
    end_year = request.args.get('end_year', type=int, default=None)
    
    start_idx, end_idx = data_cache.get_years_range(start_year, end_year)
    
    es = data_cache.es[start_idx:end_idx]
    esr1 = data_cache.esr1[start_idx:end_idx]
    esr2 = data_cache.esr2[start_idx:end_idx]
    esr3 = data_cache.esr3[start_idx:end_idx]
    
    comparison_years = data_cache.years[start_idx + 1:end_idx + 1]
    
    return jsonify({
        'comparison_years': comparison_years,
        'common_words': es,
        'avg_repetition_rate': esr1,
        'rate_vs_next': esr2,
        'rate_vs_prev': esr3,
        'labels': {
            'es': '相邻年份共同词汇数',
            'esr1': '平均重复率 (2*common/(len(A)+len(B)))',
            'esr2': '相对后一年重复率 (common/len(B))',
            'esr3': '相对前一年重复率 (common/len(A))'
        }
    })

@app.route('/api/chaogang')
def get_chaogang():
    start_year = request.args.get('start_year', type=int, default=None)
    end_year = request.args.get('end_year', type=int, default=None)
    
    filtered_years = data_cache.filter_years_by_range(start_year, end_year)
    filtered_counts = data_cache.filter_data_by_years(data_cache.notindagang, start_year, end_year)
    filtered_rates = data_cache.filter_data_by_years(data_cache.pnotindagang, start_year, end_year)
    
    trend_counts = analyze_trend(np.array(filtered_years), np.array(filtered_counts))
    trend_rates = analyze_trend(np.array(filtered_years), np.array(filtered_rates))
    
    chaogang_list = [{'word': w, 'frequency': f} for w, f in sorted(data_cache.chaogangword_freq.items(), key=lambda x: x[1], reverse=True)[:50]]
    
    return jsonify({
        'years': filtered_years,
        'chaogang_counts': filtered_counts,
        'chaogang_rates': filtered_rates,
        'trend_counts': trend_counts,
        'trend_rates': trend_rates,
        'top_chaogang_words': chaogang_list,
        'dagang_words_count': len(data_cache.dagang_words),
        'basic_words_count': len(data_cache.basic_words)
    })

@app.route('/api/multi-dimension')
def get_multi_dimension():
    start_year = request.args.get('start_year', type=int, default=None)
    end_year = request.args.get('end_year', type=int, default=None)
    year = request.args.get('year', type=int, default=None)
    
    if year is not None:
        if year in data_cache.years:
            idx = data_cache.years.index(year)
            classification = data_cache.yearly_classification[idx]
            return jsonify({
                'year': year,
                'classification': {
                    'basic': classification['basic'],
                    'high_freq': classification['high_freq'],
                    'dagang': classification['dagang'],
                    'chaogang': classification['chaogang']
                },
                'word_lists': {
                    'basic_words': classification['basic_words'][:20],
                    'high_freq_words': classification['high_freq_words'][:20],
                    'dagang_words': classification['dagang_words'][:20],
                    'chaogang_words': classification['chaogang_words'][:20]
                },
                'total_words': data_cache.eywords_volume[idx]
            })
        else:
            return jsonify({'error': 'Year not found'}), 404
    
    filtered_years = data_cache.filter_years_by_range(start_year, end_year)
    start_idx, end_idx = data_cache.get_years_range(start_year, end_year)
    
    basic_counts = []
    high_freq_counts = []
    dagang_counts = []
    chaogang_counts = []
    
    for i in range(start_idx, end_idx + 1):
        cls = data_cache.yearly_classification[i]
        basic_counts.append(cls['basic'])
        high_freq_counts.append(cls['high_freq'])
        dagang_counts.append(cls['dagang'])
        chaogang_counts.append(cls['chaogang'])
    
    total_basic = sum(basic_counts)
    total_high_freq = sum(high_freq_counts)
    total_dagang = sum(dagang_counts)
    total_chaogang = sum(chaogang_counts)
    
    return jsonify({
        'years': filtered_years,
        'basic_counts': basic_counts,
        'high_freq_counts': high_freq_counts,
        'dagang_counts': dagang_counts,
        'chaogang_counts': chaogang_counts,
        'summary': {
            'total_basic': total_basic,
            'total_high_freq': total_high_freq,
            'total_dagang': total_dagang,
            'total_chaogang': total_chaogang
        },
        'high_freq_words_count': len(data_cache.high_freq_words),
        'dagang_words_count': len(data_cache.dagang_words),
        'basic_words_count': len(data_cache.basic_words)
    })

@app.route('/api/all-time-words')
def get_all_time_words():
    words_list = sorted(list(data_cache.all_time_words))
    return jsonify({
        'count': len(words_list),
        'words': words_list
    })

@app.route('/api/frequency-distribution')
def get_frequency_distribution():
    bins = request.args.get('bins', type=int, default=10)
    distribution = analyze_frequency_distribution(data_cache.total_freq, bins)
    
    top_words = [{'word': w, 'frequency': f} for w, f in data_cache.sorted_freq[:50]]
    
    return jsonify({
        'distribution': distribution,
        'top_words': top_words,
        'total_unique_words': len(data_cache.total_freq)
    })

@app.route('/api/prediction')
def get_prediction():
    model_type = request.args.get('model', type=str, default='all')
    predict_count = request.args.get('predict_years', type=int, default=5)
    target = request.args.get('target', type=str, default='volume')
    poly_degree = request.args.get('degree', type=int, default=2)
    start_year = request.args.get('start_year', type=int, default=None)
    end_year = request.args.get('end_year', type=int, default=None)
    
    filtered_years = data_cache.filter_years_by_range(start_year, end_year)
    
    if target == 'volume':
        y_values = data_cache.filter_data_by_years(data_cache.eywords_volume, start_year, end_year)
        target_name = '每年词汇总量'
    elif target == 'new_words':
        y_values = data_cache.filter_data_by_years(data_cache.words_not_in_past, start_year, end_year)
        target_name = '每年新词数量'
    elif target == 'chaogang':
        y_values = data_cache.filter_data_by_years(data_cache.notindagang, start_year, end_year)
        target_name = '每年超纲词汇数'
    elif target == 'chaogang_rate':
        y_values = data_cache.filter_data_by_years(data_cache.pnotindagang, start_year, end_year)
        target_name = '超纲率'
    else:
        return jsonify({'error': 'Invalid target parameter'}), 400
    
    last_year = filtered_years[-1]
    predict_years = list(range(last_year + 1, last_year + 1 + predict_count))
    
    results = predict_with_models(
        np.array(filtered_years),
        np.array(y_values),
        predict_years,
        poly_degree
    )
    
    return jsonify({
        'target': target,
        'target_name': target_name,
        'historical_years': filtered_years,
        'historical_values': y_values,
        'predict_years': predict_years,
        'models': results,
        'poly_degree': poly_degree
    })

@app.route('/api/year-detail/<int:year>')
def get_year_detail(year):
    if year not in data_cache.years:
        return jsonify({'error': 'Year not found'}), 404
    
    idx = data_cache.years.index(year)
    classification = data_cache.yearly_classification[idx]
    
    year_words_freq = data_cache.eywords_freq[idx]
    sorted_words = sorted(year_words_freq.items(), key=lambda x: x[1], reverse=True)
    
    return jsonify({
        'year': year,
        'total_words': data_cache.eywords_volume[idx],
        'new_words': data_cache.words_not_in_past[idx],
        'classification': {
            'basic': classification['basic'],
            'high_freq': classification['high_freq'],
            'dagang': classification['dagang'],
            'chaogang': classification['chaogang']
        },
        'top_words': [{'word': w, 'frequency': f} for w, f in sorted_words[:50]],
        'chaogang_words': classification['chaogang_words'][:30],
        'basic_words': classification['basic_words'][:30]
    })

@app.route('/api/word-search')
def search_word():
    word = request.args.get('word', type=str, default='').lower().strip()
    if not word:
        return jsonify({'error': 'No word provided'}), 400
    
    from core.word_processor import simplify_word
    lemma = simplify_word(word)
    
    results = []
    for i, year in enumerate(data_cache.years):
        freq = data_cache.eywords_freq[i].get(lemma, 0)
        if freq > 0:
            category = 'unknown'
            if lemma in data_cache.basic_words:
                category = 'basic'
            elif lemma in data_cache.high_freq_words:
                category = 'high_freq'
            elif lemma in data_cache.dagang_words:
                category = 'dagang'
            else:
                category = 'chaogang'
            
            results.append({
                'year': year,
                'frequency': freq,
                'category': category
            })
    
    total_occurrences = sum(r['frequency'] for r in results)
    years_occurred = len(results)
    
    return jsonify({
        'searched_word': word,
        'lemma': lemma,
        'total_occurrences': total_occurrences,
        'years_occurred': years_occurred,
        'occurrences': results
    })

if __name__ == '__main__':
    print("启动考研英语真题词汇统计分析系统...")
    print(f"数据年份范围: {data_cache.years[0]} - {data_cache.years[-1]}")
    app.run(debug=False, host='0.0.0.0', port=5000)
