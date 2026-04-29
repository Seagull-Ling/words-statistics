let currentModule = 'yearly';
let yearsData = null;
let startYear = null;
let endYear = null;

const colors = {
    primary: '#667eea',
    secondary: '#764ba2',
    green: '#11998e',
    green2: '#38ef7d',
    orange: '#f5576c',
    orange2: '#f093fb',
    blue: '#4facfe',
    blue2: '#00f2fe',
    red: '#ff6b6b',
    yellow: '#feca57',
    purple: '#a55eea'
};

const colorPalette = [
    '#667eea', '#764ba2', '#11998e', '#38ef7d', 
    '#f5576c', '#f093fb', '#4facfe', '#00f2fe',
    '#ff6b6b', '#feca57', '#a55eea', '#26de81'
];

document.addEventListener('DOMContentLoaded', function() {
    initApp();
});

async function initApp() {
    showLoading();
    
    try {
        const response = await fetch('/api/years');
        yearsData = await response.json();
        
        populateYearSelectors();
        
        document.querySelectorAll('.nav-tab').forEach(tab => {
            tab.addEventListener('click', function() {
                switchModule(this.dataset.module);
            });
        });
        
        document.getElementById('applyFilter').addEventListener('click', function() {
            loadModuleData();
        });
        
        document.getElementById('startYear').addEventListener('change', function() {
            validateYearRange();
        });
        
        document.getElementById('endYear').addEventListener('change', function() {
            validateYearRange();
        });
        
        document.getElementById('modelType').addEventListener('change', function() {
            toggleDegreeControl();
        });
        
        loadModuleData();
    } catch (error) {
        console.error('初始化失败:', error);
        showError('初始化失败，请刷新页面重试');
    } finally {
        hideLoading();
    }
}

function populateYearSelectors() {
    const startSelect = document.getElementById('startYear');
    const endSelect = document.getElementById('endYear');
    
    yearsData.years.forEach(year => {
        const option1 = document.createElement('option');
        option1.value = year;
        option1.textContent = year + '年';
        startSelect.appendChild(option1);
        
        const option2 = document.createElement('option');
        option2.value = year;
        option2.textContent = year + '年';
        endSelect.appendChild(option2);
    });
    
    startSelect.value = yearsData.start_year;
    endSelect.value = yearsData.end_year;
    
    startYear = yearsData.start_year;
    endYear = yearsData.end_year;
}

function validateYearRange() {
    const start = parseInt(document.getElementById('startYear').value);
    const end = parseInt(document.getElementById('endYear').value);
    
    if (start > end) {
        document.getElementById('endYear').value = start;
    }
}

function switchModule(module) {
    currentModule = module;
    
    document.querySelectorAll('.nav-tab').forEach(tab => {
        tab.classList.remove('active');
        if (tab.dataset.module === module) {
            tab.classList.add('active');
        }
    });
    
    const modelControl = document.getElementById('modelControl');
    const degreeControl = document.getElementById('degreeControl');
    const targetControl = document.getElementById('targetControl');
    const predictYearsControl = document.getElementById('predictYearsControl');
    
    if (module === 'prediction') {
        modelControl.style.display = 'flex';
        targetControl.style.display = 'flex';
        predictYearsControl.style.display = 'flex';
        toggleDegreeControl();
    } else {
        modelControl.style.display = 'none';
        degreeControl.style.display = 'none';
        targetControl.style.display = 'none';
        predictYearsControl.style.display = 'none';
    }
    
    loadModuleData();
}

function toggleDegreeControl() {
    const modelType = document.getElementById('modelType').value;
    const degreeControl = document.getElementById('degreeControl');
    
    if (modelType === 'polynomial' || modelType === 'all') {
        degreeControl.style.display = 'flex';
    } else {
        degreeControl.style.display = 'none';
    }
}

async function loadModuleData() {
    showLoading();
    
    startYear = parseInt(document.getElementById('startYear').value);
    endYear = parseInt(document.getElementById('endYear').value);
    
    try {
        switch (currentModule) {
            case 'yearly':
                await loadYearlyModule();
                break;
            case 'newwords':
                await loadNewWordsModule();
                break;
            case 'repetition':
                await loadRepetitionModule();
                break;
            case 'chaogang':
                await loadChaogangModule();
                break;
            case 'multidim':
                await loadMultiDimModule();
                break;
            case 'prediction':
                await loadPredictionModule();
                break;
            case 'search':
                await loadSearchModule();
                break;
        }
    } catch (error) {
        console.error('加载数据失败:', error);
        showError('加载数据失败，请重试');
    } finally {
        hideLoading();
    }
}

async function loadYearlyModule() {
    const response = await fetch(`/api/yearly-words?start_year=${startYear}&end_year=${endYear}`);
    const data = await response.json();
    
    const content = document.getElementById('moduleContent');
    content.innerHTML = `
        <h2 class="section-title">年份词汇统计</h2>
        <div class="info-box">
            <h4>趋势分析</h4>
            <p>整体趋势: <strong>${data.trend_analysis.trend}</strong> | 
               线性方程: ${data.trend_analysis.linear_equation} | 
               R² = ${data.trend_analysis.r_squared.toFixed(4)}</p>
        </div>
        <div class="stats-cards">
            <div class="stat-card">
                <div class="value">${data.years.length}</div>
                <div class="label">分析年份数</div>
            </div>
            <div class="stat-card green">
                <div class="value">${data.max_volume}</div>
                <div class="label">最高词汇量</div>
            </div>
            <div class="stat-card orange">
                <div class="value">${data.min_volume}</div>
                <div class="label">最低词汇量</div>
            </div>
            <div class="stat-card blue">
                <div class="value">${Math.round(data.avg_volume)}</div>
                <div class="label">平均词汇量</div>
            </div>
        </div>
        <div id="yearlyChart" class="chart-container"></div>
        <h3 style="margin-top:30px;">历年词汇量明细</h3>
        <table class="data-table">
            <thead>
                <tr>
                    <th>年份</th>
                    <th>词汇量</th>
                    <th>年份</th>
                    <th>词汇量</th>
                    <th>年份</th>
                    <th>词汇量</th>
                </tr>
            </thead>
            <tbody id="yearlyTableBody"></tbody>
        </table>
    `;
    
    plotYearlyChart(data);
    populateYearlyTable(data);
}

function plotYearlyChart(data) {
    const trace1 = {
        x: data.years,
        y: data.volumes,
        mode: 'lines+markers',
        name: '词汇量',
        line: { color: colors.primary, width: 3 },
        marker: { size: 8, color: colors.primary }
    };
    
    const trace2 = {
        x: data.years,
        y: data.trend_analysis.slope * data.years + data.trend_analysis.intercept,
        mode: 'lines',
        name: '趋势线',
        line: { color: colors.orange, width: 2, dash: 'dash' }
    };
    
    const layout = {
        title: '历年考研英语真题词汇量变化',
        xaxis: {
            title: '年份',
            gridcolor: '#eee',
            rangeslider: { visible: true }
        },
        yaxis: {
            title: '词汇量',
            gridcolor: '#eee'
        },
        hovermode: 'x unified',
        showlegend: true,
        autosize: true
    };
    
    const config = {
        responsive: true,
        displayModeBar: true,
        modeBarButtonsToRemove: ['lasso2d', 'select2d'],
        displaylogo: false
    };
    
    Plotly.newPlot('yearlyChart', [trace1, trace2], layout, config);
}

function populateYearlyTable(data) {
    const tbody = document.getElementById('yearlyTableBody');
    const rows = [];
    
    for (let i = 0; i < data.years.length; i += 3) {
        const cells = [];
        for (let j = 0; j < 3; j++) {
            if (i + j < data.years.length) {
                cells.push(`<td>${data.years[i + j]}</td><td>${data.volumes[i + j]}</td>`);
            } else {
                cells.push(`<td></td><td></td>`);
            }
        }
        rows.push(`<tr>${cells.join('')}</tr>`);
    }
    
    tbody.innerHTML = rows.join('');
}

async function loadNewWordsModule() {
    const response = await fetch(`/api/new-words?start_year=${startYear}&end_year=${endYear}`);
    const data = await response.json();
    
    const content = document.getElementById('moduleContent');
    content.innerHTML = `
        <h2 class="section-title">新词分析</h2>
        <div class="info-box">
            <h4>说明</h4>
            <p>新词指的是当年真题中首次出现、在之前所有年份真题中从未出现过的词汇。</p>
        </div>
        <div class="stats-cards">
            <div class="stat-card">
                <div class="value">${data.total_new_words}</div>
                <div class="label">累计新词总数</div>
            </div>
            <div class="stat-card green">
                <div class="value">${data.max_new_words_year}</div>
                <div class="label">新词最多年份</div>
            </div>
            <div class="stat-card orange">
                <div class="value">${Math.max(...data.new_words)}</div>
                <div class="label">单年最大新词数</div>
            </div>
            <div class="stat-card blue">
                <div class="value">${data.trend_analysis.trend}</div>
                <div class="label">整体趋势</div>
            </div>
        </div>
        <div class="chart-row">
            <div id="newWordsChart" class="chart-container"></div>
            <div id="newWordsPieChart" class="chart-container"></div>
        </div>
    `;
    
    plotNewWordsChart(data);
}

function plotNewWordsChart(data) {
    const trace1 = {
        x: data.years,
        y: data.new_words,
        type: 'bar',
        name: '新词数量',
        marker: {
            color: data.new_words.map((v, i) => {
                if (i === 0) return colors.orange;
                return colors.primary;
            }),
            opacity: 0.8
        }
    };
    
    const layout1 = {
        title: '历年新词数量变化',
        xaxis: { title: '年份', gridcolor: '#eee' },
        yaxis: { title: '新词数量', gridcolor: '#eee' },
        hovermode: 'x unified',
        barmode: 'group'
    };
    
    Plotly.newPlot('newWordsChart', [trace1], layout1, { responsive: true });
    
    const cumulative = [];
    let sum = 0;
    data.new_words.forEach(v => {
        sum += v;
        cumulative.push(sum);
    });
    
    const labels = ['1980年基础词汇'];
    const values = [data.new_words[0]];
    const colors_pie = [colors.primary];
    
    const decades = [
        { label: '1981-1989', start: 1, end: 9 },
        { label: '1990-1999', start: 10, end: 19 },
        { label: '2000-2009', start: 20, end: 29 },
        { label: '2010-2012', start: 30, end: 32 }
    ];
    
    let colorIndex = 1;
    decades.forEach(d => {
        let decSum = 0;
        for (let i = d.start; i <= d.end && i < data.new_words.length; i++) {
            decSum += data.new_words[i];
        }
        if (decSum > 0) {
            labels.push(d.label + '新词');
            values.push(decSum);
            colors_pie.push(colorPalette[colorIndex % colorPalette.length]);
            colorIndex++;
        }
    });
    
    const trace2 = {
        values: values,
        labels: labels,
        type: 'pie',
        textinfo: 'label+percent',
        textposition: 'inside',
        marker: { colors: colors_pie },
        hole: 0.4
    };
    
    const layout2 = {
        title: '各年代新词占比',
        showlegend: true
    };
    
    Plotly.newPlot('newWordsPieChart', [trace2], layout2, { responsive: true });
}

async function loadRepetitionModule() {
    const response = await fetch(`/api/repetition?start_year=${startYear}&end_year=${endYear}`);
    const data = await response.json();
    
    const content = document.getElementById('moduleContent');
    content.innerHTML = `
        <h2 class="section-title">重复率分析</h2>
        <div class="info-box">
            <h4>重复率计算方式说明</h4>
            <p>
                <strong>平均重复率:</strong> 2*共同词汇数/(前一年词汇量+后一年词汇量)<br>
                <strong>相对后一年:</strong> 共同词汇数/后一年词汇量<br>
                <strong>相对前一年:</strong> 共同词汇数/前一年词汇量
            </p>
        </div>
        <div class="tabs-sub" id="repetitionTabs">
            <button class="tab-sub active" data-tab="count">共同词汇数</button>
            <button class="tab-sub" data-tab="rate">重复率</button>
        </div>
        <div id="repetitionCount" class="chart-container"></div>
        <div id="repetitionRate" class="chart-container" style="display:none;"></div>
    `;
    
    plotRepetitionCharts(data);
    
    document.querySelectorAll('#repetitionTabs .tab-sub').forEach(tab => {
        tab.addEventListener('click', function() {
            document.querySelectorAll('#repetitionTabs .tab-sub').forEach(t => t.classList.remove('active'));
            this.classList.add('active');
            
            const tabName = this.dataset.tab;
            document.getElementById('repetitionCount').style.display = tabName === 'count' ? 'block' : 'none';
            document.getElementById('repetitionRate').style.display = tabName === 'rate' ? 'block' : 'none';
        });
    });
}

function plotRepetitionCharts(data) {
    const trace1 = {
        x: data.comparison_years,
        y: data.common_words,
        type: 'bar',
        name: '共同词汇数',
        marker: { color: colors.primary, opacity: 0.8 }
    };
    
    const layout1 = {
        title: '相邻年份共同词汇数',
        xaxis: { title: '对比年份', gridcolor: '#eee' },
        yaxis: { title: '共同词汇数', gridcolor: '#eee' }
    };
    
    Plotly.newPlot('repetitionCount', [trace1], layout1, { responsive: true });
    
    const trace2 = {
        x: data.comparison_years,
        y: data.avg_repetition_rate.map(v => (v * 100).toFixed(2)),
        mode: 'lines+markers',
        name: '平均重复率',
        line: { color: colors.primary, width: 3 },
        marker: { size: 8 }
    };
    
    const trace3 = {
        x: data.comparison_years,
        y: data.rate_vs_next.map(v => (v * 100).toFixed(2)),
        mode: 'lines+markers',
        name: '相对后一年',
        line: { color: colors.green, width: 2, dash: 'dot' },
        marker: { size: 6 }
    };
    
    const trace4 = {
        x: data.comparison_years,
        y: data.rate_vs_prev.map(v => (v * 100).toFixed(2)),
        mode: 'lines+markers',
        name: '相对前一年',
        line: { color: colors.orange, width: 2, dash: 'dot' },
        marker: { size: 6 }
    };
    
    const layout2 = {
        title: '相邻年份词汇重复率 (%)',
        xaxis: { title: '对比年份', gridcolor: '#eee' },
        yaxis: { title: '重复率 (%)', gridcolor: '#eee' },
        hovermode: 'x unified',
        showlegend: true
    };
    
    Plotly.newPlot('repetitionRate', [trace2, trace3, trace4], layout2, { responsive: true });
}

async function loadChaogangModule() {
    const response = await fetch(`/api/chaogang?start_year=${startYear}&end_year=${endYear}`);
    const data = await response.json();
    
    const content = document.getElementById('moduleContent');
    content.innerHTML = `
        <h2 class="section-title">超纲率分析</h2>
        <div class="info-box">
            <h4>超纲词汇定义</h4>
            <p>
                超纲词汇指不在大纲词汇表(5495个)和基础词汇表中的词汇。<br>
                大纲词汇数: ${data.dagang_words_count} | 基础词汇数: ${data.basic_words_count}
            </p>
        </div>
        <div class="stats-cards">
            <div class="stat-card">
                <div class="value">${(Math.max(data.chaogang_rates) * 100).toFixed(1)}%</div>
                <div class="label">最高超纲率</div>
            </div>
            <div class="stat-card green">
                <div class="value">${(Math.min(data.chaogang_rates) * 100).toFixed(1)}%</div>
                <div class="label">最低超纲率</div>
            </div>
            <div class="stat-card orange">
                <div class="value">${(data.chaogang_rates.reduce((a,b)=>a+b,0)/data.chaogang_rates.length * 100).toFixed(1)}%</div>
                <div class="label">平均超纲率</div>
            </div>
            <div class="stat-card blue">
                <div class="value">${data.top_chaogang_words.length}</div>
                <div class="label">常见超纲词</div>
            </div>
        </div>
        <div class="chart-row">
            <div id="chaogangCountChart" class="chart-container"></div>
            <div id="chaogangRateChart" class="chart-container"></div>
        </div>
        <h3 style="margin-top:30px;">高频超纲词汇 (出现次数&ge;2)</h3>
        <div class="word-grid" id="chaogangWordsGrid"></div>
    `;
    
    plotChaogangCharts(data);
    
    const grid = document.getElementById('chaogangWordsGrid');
    grid.innerHTML = data.top_chaogang_words
        .filter(w => w.frequency >= 2)
        .slice(0, 50)
        .map(w => `<span class="word-tag chaogang">${w.word} (${w.frequency}次)</span>`)
        .join('');
}

function plotChaogangCharts(data) {
    const trace1 = {
        x: data.years,
        y: data.chaogang_counts,
        type: 'bar',
        name: '超纲词汇数',
        marker: { color: colors.orange, opacity: 0.8 }
    };
    
    const layout1 = {
        title: '历年超纲词汇数量',
        xaxis: { title: '年份', gridcolor: '#eee' },
        yaxis: { title: '超纲词汇数', gridcolor: '#eee' }
    };
    
    Plotly.newPlot('chaogangCountChart', [trace1], layout1, { responsive: true });
    
    const trace2 = {
        x: data.years,
        y: data.chaogang_rates.map(v => (v * 100).toFixed(2)),
        mode: 'lines+markers',
        name: '超纲率',
        line: { color: colors.orange, width: 3 },
        marker: { size: 8, color: colors.orange }
    };
    
    const layout2 = {
        title: '历年超纲率变化 (%)',
        xaxis: { title: '年份', gridcolor: '#eee', rangeslider: { visible: true } },
        yaxis: { title: '超纲率 (%)', gridcolor: '#eee' },
        hovermode: 'x unified'
    };
    
    Plotly.newPlot('chaogangRateChart', [trace2], layout2, { responsive: true });
}

async function loadMultiDimModule() {
    const response = await fetch(`/api/multi-dimension?start_year=${startYear}&end_year=${endYear}`);
    const data = await response.json();
    
    const content = document.getElementById('moduleContent');
    content.innerHTML = `
        <h2 class="section-title">多维度词汇分层</h2>
        <div class="info-box">
            <h4>词汇分类标准</h4>
            <p>
                <strong>基础词汇:</strong> 简单基础词汇 (来自基础词汇表)<br>
                <strong>高频词汇:</strong> 在历年真题中出现5次以上的词汇<br>
                <strong>大纲词汇:</strong> 考研英语大纲词汇 (5495个)<br>
                <strong>超纲词汇:</strong> 不属于以上三类的词汇
            </p>
        </div>
        <div class="stats-cards">
            <div class="stat-card green">
                <div class="value">${data.summary.total_basic}</div>
                <div class="label">基础词汇总计</div>
            </div>
            <div class="stat-card blue">
                <div class="value">${data.summary.total_high_freq}</div>
                <div class="label">高频词汇总计</div>
            </div>
            <div class="stat-card">
                <div class="value">${data.summary.total_dagang}</div>
                <div class="label">大纲词汇总计</div>
            </div>
            <div class="stat-card orange">
                <div class="value">${data.summary.total_chaogang}</div>
                <div class="label">超纲词汇总计</div>
            </div>
        </div>
        <div class="tabs-sub" id="multidimTabs">
            <button class="tab-sub active" data-tab="stacked">堆积图</button>
            <button class="tab-sub" data-tab="pie">饼图分布</button>
            <button class="tab-sub" data-tab="yearly">分年详情</button>
        </div>
        <div id="multidimStacked" class="chart-container"></div>
        <div id="multidimPie" class="chart-container" style="display:none;"></div>
        <div id="multidimYearly" style="display:none;">
            <div class="control-row" style="margin-bottom:15px;">
                <div class="control-group">
                    <label>选择年份查看详情</label>
                    <select id="yearDetailSelect"></select>
                </div>
                <div class="control-group">
                    <label>&nbsp;</label>
                    <button class="btn btn-primary" id="viewYearDetail">查看详情</button>
                </div>
            </div>
            <div id="yearDetailContent"></div>
        </div>
    `;
    
    plotMultiDimCharts(data);
    
    const yearSelect = document.getElementById('yearDetailSelect');
    data.years.forEach(year => {
        const option = document.createElement('option');
        option.value = year;
        option.textContent = year + '年';
        yearSelect.appendChild(option);
    });
    
    document.querySelectorAll('#multidimTabs .tab-sub').forEach(tab => {
        tab.addEventListener('click', function() {
            document.querySelectorAll('#multidimTabs .tab-sub').forEach(t => t.classList.remove('active'));
            this.classList.add('active');
            
            const tabName = this.dataset.tab;
            document.getElementById('multidimStacked').style.display = tabName === 'stacked' ? 'block' : 'none';
            document.getElementById('multidimPie').style.display = tabName === 'pie' ? 'block' : 'none';
            document.getElementById('multidimYearly').style.display = tabName === 'yearly' ? 'block' : 'none';
        });
    });
    
    document.getElementById('viewYearDetail').addEventListener('click', async function() {
        const year = document.getElementById('yearDetailSelect').value;
        await loadYearDetail(year);
    });
}

function plotMultiDimCharts(data) {
    const trace1 = {
        x: data.years,
        y: data.basic_counts,
        name: '基础词汇',
        type: 'bar',
        marker: { color: colors.green2 }
    };
    
    const trace2 = {
        x: data.years,
        y: data.high_freq_counts,
        name: '高频词汇',
        type: 'bar',
        marker: { color: colors.blue2 }
    };
    
    const trace3 = {
        x: data.years,
        y: data.dagang_counts,
        name: '大纲词汇',
        type: 'bar',
        marker: { color: colors.primary }
    };
    
    const trace4 = {
        x: data.years,
        y: data.chaogang_counts,
        name: '超纲词汇',
        type: 'bar',
        marker: { color: colors.orange }
    };
    
    const layout1 = {
        title: '历年各类词汇分布 (堆积图)',
        xaxis: { title: '年份', gridcolor: '#eee' },
        yaxis: { title: '词汇数量', gridcolor: '#eee' },
        barmode: 'stack',
        showlegend: true
    };
    
    Plotly.newPlot('multidimStacked', [trace1, trace2, trace3, trace4], layout1, { responsive: true });
    
    const total = data.summary.total_basic + data.summary.total_high_freq + 
                  data.summary.total_dagang + data.summary.total_chaogang;
    
    const trace5 = {
        values: [
            data.summary.total_basic,
            data.summary.total_high_freq,
            data.summary.total_dagang,
            data.summary.total_chaogang
        ],
        labels: ['基础词汇', '高频词汇', '大纲词汇', '超纲词汇'],
        type: 'pie',
        textinfo: 'label+percent+value',
        textposition: 'inside',
        marker: { 
            colors: [colors.green2, colors.blue2, colors.primary, colors.orange] 
        },
        hole: 0.4
    };
    
    const layout2 = {
        title: `词汇分类总体分布 (总计 ${total} 词次)`,
        showlegend: true
    };
    
    Plotly.newPlot('multidimPie', [trace5], layout2, { responsive: true });
}

async function loadYearDetail(year) {
    const response = await fetch(`/api/multi-dimension?year=${year}`);
    const data = await response.json();
    
    const content = document.getElementById('yearDetailContent');
    const total = data.classification.basic + data.classification.high_freq + 
                  data.classification.dagang + data.classification.chaogang;
    
    content.innerHTML = `
        <div class="stats-cards">
            <div class="stat-card green">
                <div class="value">${data.classification.basic}</div>
                <div class="label">基础词汇</div>
            </div>
            <div class="stat-card blue">
                <div class="value">${data.classification.high_freq}</div>
                <div class="label">高频词汇</div>
            </div>
            <div class="stat-card">
                <div class="value">${data.classification.dagang}</div>
                <div class="label">大纲词汇</div>
            </div>
            <div class="stat-card orange">
                <div class="value">${data.classification.chaogang}</div>
                <div class="label">超纲词汇</div>
            </div>
        </div>
        <h3>基础词汇示例</h3>
        <div class="word-grid">${data.word_lists.basic_words.map(w => `<span class="word-tag basic">${w}</span>`).join('')}</div>
        <h3 style="margin-top:20px;">高频词汇示例</h3>
        <div class="word-grid">${data.word_lists.high_freq_words.map(w => `<span class="word-tag high_freq">${w}</span>`).join('')}</div>
        <h3 style="margin-top:20px;">大纲词汇示例</h3>
        <div class="word-grid">${data.word_lists.dagang_words.map(w => `<span class="word-tag dagang">${w}</span>`).join('')}</div>
        <h3 style="margin-top:20px;">超纲词汇示例</h3>
        <div class="word-grid">${data.word_lists.chaogang_words.map(w => `<span class="word-tag chaogang">${w}</span>`).join('')}</div>
    `;
}

async function loadPredictionModule() {
    const modelType = document.getElementById('modelType').value;
    const polyDegree = document.getElementById('polyDegree').value;
    const predictTarget = document.getElementById('predictTarget').value;
    const predictYears = document.getElementById('predictYears').value;
    
    const url = `/api/prediction?model=${modelType}&degree=${polyDegree}&target=${predictTarget}&predict_years=${predictYears}&start_year=${startYear}&end_year=${endYear}`;
    const response = await fetch(url);
    const data = await response.json();
    
    const content = document.getElementById('moduleContent');
    content.innerHTML = `
        <h2 class="section-title">预测分析</h2>
        <div class="info-box">
            <h4>预测模型说明</h4>
            <p>
                <strong>线性回归:</strong> 使用简单线性方程 y = ax + b 拟合趋势<br>
                <strong>多项式回归:</strong> 使用n次多项式拟合数据 (可调整次数)<br>
                <strong>指数平滑 (Holt方法):</strong> 考虑水平和趋势的时间序列预测方法<br>
                <strong>移动平均:</strong> 使用最近5年数据的平均值进行预测
            </p>
        </div>
        <div class="stats-cards">
            <div class="stat-card">
                <div class="value">${data.historical_years.length}</div>
                <div class="label">历史数据年数</div>
            </div>
            <div class="stat-card green">
                <div class="value">${predictYears}</div>
                <div class="label">预测年数</div>
            </div>
            <div class="stat-card blue">
                <div class="value">${data.predict_years[0]}-${data.predict_years[data.predict_years.length-1]}</div>
                <div class="label">预测年份范围</div>
            </div>
        </div>
        <div id="predictionChart" class="chart-container"></div>
        <div id="predictionDetails"></div>
    `;
    
    plotPredictionChart(data, modelType);
    showPredictionDetails(data, modelType);
}

function plotPredictionChart(data, modelType) {
    const traces = [];
    
    traces.push({
        x: data.historical_years,
        y: data.historical_values,
        mode: 'lines+markers',
        name: '历史数据',
        line: { color: colors.primary, width: 3 },
        marker: { size: 8 }
    });
    
    const modelsToPlot = modelType === 'all' ? 
        ['linear', 'polynomial', 'exponential_smoothing', 'moving_average'] : 
        [modelType];
    
    const modelColors = {
        linear: colors.orange,
        polynomial: colors.green,
        exponential_smoothing: colors.blue,
        moving_average: colors.purple
    };
    
    const modelNames = {
        linear: '线性回归',
        polynomial: '多项式回归',
        exponential_smoothing: '指数平滑',
        moving_average: '移动平均'
    };
    
    modelsToPlot.forEach((modelName, index) => {
        const model = data.models[modelName];
        if (model && !model.error) {
            const allX = [...data.historical_years, ...model.predict_years];
            const allY = [...model.fitted_values, ...model.predictions];
            
            traces.push({
                x: allX,
                y: allY,
                mode: 'lines',
                name: modelNames[modelName] + ' (拟合+预测)',
                line: { 
                    color: modelColors[modelName], 
                    width: 2,
                    dash: index === 0 ? 'solid' : 'dot'
                }
            });
            
            traces.push({
                x: model.predict_years,
                y: model.predictions,
                mode: 'markers',
                name: modelNames[modelName] + ' 预测值',
                marker: { 
                    size: 10, 
                    color: modelColors[modelName],
                    symbol: 'diamond'
                }
            });
        }
    });
    
    const layout = {
        title: `${data.target_name} - 历史数据与预测`,
        xaxis: { 
            title: '年份', 
            gridcolor: '#eee',
            rangeslider: { visible: true }
        },
        yaxis: { title: data.target_name, gridcolor: '#eee' },
        hovermode: 'x unified',
        showlegend: true,
        autosize: true
    };
    
    Plotly.newPlot('predictionChart', traces, layout, { responsive: true });
}

function showPredictionDetails(data, modelType) {
    const detailsDiv = document.getElementById('predictionDetails');
    let html = '<h3>预测详情</h3>';
    
    const modelsToShow = modelType === 'all' ? 
        ['linear', 'polynomial', 'exponential_smoothing', 'moving_average'] : 
        [modelType];
    
    const modelNames = {
        linear: '线性回归',
        polynomial: '多项式回归',
        exponential_smoothing: '指数平滑',
        moving_average: '移动平均'
    };
    
    html += '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:20px;">';
    
    modelsToShow.forEach(modelName => {
        const model = data.models[modelName];
        if (model && !model.error) {
            html += `
                <div style="background:#f8f9fa;padding:20px;border-radius:10px;">
                    <h4 style="color:#667eea;margin-bottom:10px;">${modelNames[modelName]}</h4>
                    ${model.equation ? `<p><strong>方程:</strong> ${model.equation}</p>` : ''}
                    ${model.trend ? `<p><strong>趋势:</strong> ${model.trend}</p>` : ''}
                    ${model.r_squared !== undefined ? `<p><strong>R²:</strong> ${model.r_squared.toFixed(4)}</p>` : ''}
                    <p style="margin-top:10px;"><strong>预测结果:</strong></p>
                    <table class="data-table" style="font-size:13px;">
                        <thead><tr><th>年份</th><th>预测值</th></tr></thead>
                        <tbody>
                            ${model.predict_years.map((y, i) => 
                                `<tr><td>${y}</td><td>${typeof model.predictions[i] === 'number' ? model.predictions[i].toFixed(2) : model.predictions[i]}</td></tr>`
                            ).join('')}
                        </tbody>
                    </table>
                </div>
            `;
        }
    });
    
    html += '</div>';
    detailsDiv.innerHTML = html;
}

async function loadSearchModule() {
    const content = document.getElementById('moduleContent');
    content.innerHTML = `
        <h2 class="section-title">词汇检索</h2>
        <div class="info-box">
            <h4>功能说明</h4>
            <p>输入一个英文单词，查询该词在历年真题中的出现频率、出现年份以及所属分类。</p>
        </div>
        <div class="search-box">
            <div class="control-group">
                <label>输入单词</label>
                <input type="text" id="searchWord" placeholder="例如: research, study, analysis">
            </div>
            <button class="btn btn-primary" id="searchBtn">搜索</button>
        </div>
        <div id="searchResults"></div>
        <h3 style="margin-top:30px;">历年所有年份都出现的词汇 (共 <span id="allTimeCount">0</span> 个)</h3>
        <div class="word-grid" id="allTimeWords"></div>
    `;
    
    document.getElementById('searchBtn').addEventListener('click', performSearch);
    document.getElementById('searchWord').addEventListener('keypress', function(e) {
        if (e.key === 'Enter') performSearch();
    });
    
    loadAllTimeWords();
}

async function performSearch() {
    const word = document.getElementById('searchWord').value.trim().toLowerCase();
    if (!word) {
        alert('请输入要搜索的单词');
        return;
    }
    
    showLoading();
    
    try {
        const response = await fetch(`/api/word-search?word=${encodeURIComponent(word)}`);
        const data = await response.json();
        
        const resultsDiv = document.getElementById('searchResults');
        
        if (data.error) {
            resultsDiv.innerHTML = `<div class="info-box" style="background:#fff3cd;border-left-color:#feca57;"><h4>未找到</h4><p>${data.error}</p></div>`;
            return;
        }
        
        const categoryNames = {
            basic: '基础词汇',
            high_freq: '高频词汇',
            dagang: '大纲词汇',
            chaogang: '超纲词汇'
        };
        
        const categoryColors = {
            basic: 'basic',
            high_freq: 'high_freq',
            dagang: 'dagang',
            chaogang: 'chaogang'
        };
        
        let html = `
            <div class="stats-cards">
                <div class="stat-card">
                    <div class="value">${data.total_occurrences}</div>
                    <div class="label">总出现次数</div>
                </div>
                <div class="stat-card green">
                    <div class="value">${data.years_occurred}</div>
                    <div class="label">出现年数</div>
                </div>
            </div>
            <div class="info-box">
                <h4>词汇信息</h4>
                <p>
                    搜索词: <strong>${data.searched_word}</strong> | 
                    词形还原: <strong>${data.lemma}</strong>
                </p>
            </div>
        `;
        
        if (data.occurrences.length > 0) {
            html += `
                <h3>历年出现情况</h3>
                <div id="searchChart" class="chart-container small"></div>
                <table class="data-table">
                    <thead>
                        <tr><th>年份</th><th>出现次数</th><th>分类</th></tr>
                    </thead>
                    <tbody>
                        ${data.occurrences.map(o => `
                            <tr>
                                <td>${o.year}</td>
                                <td>${o.frequency}</td>
                                <td><span class="word-tag ${categoryColors[o.category]}">${categoryNames[o.category]}</span></td>
                            </tr>
                        `).join('')}
                    </tbody>
                </table>
            `;
        } else {
            html += `<div class="info-box" style="background:#f8d7da;border-left-color:#ff6b6b;"><h4>无结果</h4><p>该词在历年真题中未出现。</p></div>`;
        }
        
        resultsDiv.innerHTML = html;
        
        if (data.occurrences.length > 0) {
            const trace = {
                x: data.occurrences.map(o => o.year),
                y: data.occurrences.map(o => o.frequency),
                type: 'bar',
                marker: { color: colors.primary }
            };
            
            const layout = {
                title: `"${data.lemma}" 历年出现频率`,
                xaxis: { title: '年份' },
                yaxis: { title: '出现次数' }
            };
            
            Plotly.newPlot('searchChart', [trace], layout, { responsive: true });
        }
    } catch (error) {
        console.error('搜索失败:', error);
        showError('搜索失败，请重试');
    } finally {
        hideLoading();
    }
}

async function loadAllTimeWords() {
    try {
        const response = await fetch('/api/all-time-words');
        const data = await response.json();
        
        document.getElementById('allTimeCount').textContent = data.count;
        document.getElementById('allTimeWords').innerHTML = 
            data.words.map(w => `<span class="word-tag basic">${w}</span>`).join('');
    } catch (error) {
        console.error('加载所有年份词汇失败:', error);
    }
}

function showLoading() {
    document.getElementById('loading').style.display = 'block';
    document.getElementById('moduleContent').style.display = 'none';
}

function hideLoading() {
    document.getElementById('loading').style.display = 'none';
    document.getElementById('moduleContent').style.display = 'block';
}

function showError(message) {
    const content = document.getElementById('moduleContent');
    content.innerHTML = `
        <div class="info-box" style="background:#f8d7da;border-left-color:#ff6b6b;">
            <h4>错误</h4>
            <p>${message}</p>
        </div>
    `;
}
