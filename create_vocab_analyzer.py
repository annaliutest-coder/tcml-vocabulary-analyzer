import json
import os
import re

# Consts
VOCAB_FILE = 'vocabulary.json'
OUTPUT_HTML = 'vocab_analyzer.html'

def generate_html():
    # 1. Load Vocabulary
    if not os.path.exists(VOCAB_FILE):
        print(f"Error: {VOCAB_FILE} not found.")
        return

    with open(VOCAB_FILE, 'r', encoding='utf-8') as f:
        raw_data = json.load(f)

    # 2. Process Data
    vocab_db = {}
    
    # Sort keys: B1L1, B1L2... B2L1...
    def sort_key(k):
        # Parse B<num>L<num>
        m = re.match(r'B(\d+)L(\d+)', k)
        if m:
            return (int(m.group(1)), int(m.group(2)))
        return (100, 100) # Fallback

    sorted_lessons = sorted(raw_data.keys(), key=sort_key)
    
    for lesson_code in sorted_lessons:
        match = re.match(r'B(\d+)L(\d+)', lesson_code)
        if match:
            book = f"B{match.group(1)}"
            words = raw_data[lesson_code]
            for word in words:
                if word not in vocab_db:
                    vocab_db[word] = {
                        "level": book,
                        "lesson": lesson_code,
                        "full_code": lesson_code
                    }
    
    # Convert to JSON string for embedding
    js_vocab_data = json.dumps(vocab_db, ensure_ascii=False)

    # 3. Build HTML
    html_template = f"""<!DOCTYPE html>
<html lang="zh-TW">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>華語文章詞彙分級分析器 | TCML Vocabulary Analyzer</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&family=Noto+Sans+TC:wght@300;400;500;700&display=swap" rel="stylesheet">
    <style>
        :root {{
            --primary: #2563EB;
            --primary-dark: #1E40AF;
            --bg-color: #F8FAFC;
            --surface: #FFFFFF;
            --text-main: #1E293B;
            --text-secondary: #64748B;
            --border: #E2E8F0;
            
            /* Level Colors */
            --c-b1: #10B981; /* Green */
            --c-b2: #3B82F6; /* Blue */
            --c-b3: #8B5CF6; /* Purple */
            --c-b4: #F59E0B; /* Orange */
            --c-b5: #EF4444; /* Red */
            --c-b6: #EC4899; /* Pink */
            --c-unknown: #94A3B8; /* Gray */
        }}

        * {{ box-sizing: border-box; }}
        
        body {{
            font-family: 'Inter', 'Noto Sans TC', sans-serif;
            background-color: var(--bg-color);
            color: var(--text-main);
            margin: 0;
            padding: 0;
            height: 100vh;
            display: flex;
            flex-direction: column;
        }}

        header {{
            background: var(--surface);
            padding: 1rem 2rem;
            border-bottom: 1px solid var(--border);
            display: flex;
            justify-content: space-between;
            align-items: center;
            box-shadow: 0 1px 3px rgba(0,0,0,0.05);
        }}

        h1 {{ margin: 0; font-size: 1.25rem; font-weight: 700; color: var(--primary-dark); }}
        
        main {{
            flex: 1;
            display: flex;
            overflow: hidden;
            flex-direction: row;
        }}

        /* Left Panel: Input */
        .input-panel {{
            width: 40%;
            padding: 1.5rem;
            display: flex;
            flex-direction: column;
            border-right: 1px solid var(--border);
            background: var(--surface);
        }}

        .panel-title {{
            font-size: 1rem;
            font-weight: 600;
            margin-bottom: 1rem;
            color: var(--text-main);
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}

        textarea {{
            flex: 1;
            width: 100%;
            padding: 1rem;
            border: 1px solid var(--border);
            border-radius: 0.5rem;
            resize: none;
            font-family: 'Noto Sans TC', sans-serif;
            font-size: 1rem;
            line-height: 1.6;
            outline: none;
            transition: border-color 0.2s;
        }}

        textarea:focus {{ border-color: var(--primary); }}

        .action-bar {{
            margin-top: 1rem;
            display: flex;
            gap: 1rem;
        }}

        button {{
            background-color: var(--primary);
            color: white;
            border: none;
            padding: 0.75rem 1.5rem;
            border-radius: 0.5rem;
            cursor: pointer;
            font-weight: 600;
            transition: background 0.2s;
        }}

        button:hover {{ background-color: var(--primary-dark); }}
        button.secondary {{ background-color: white; color: var(--text-secondary); border: 1px solid var(--border); }}
        button.secondary:hover {{ background-color: var(--bg-color); }}

        /* Right Panel: Analysis */
        .analysis-panel {{
            width: 60%;
            padding: 1.5rem;
            overflow-y: auto;
            background: var(--bg-color);
        }}

        /* Filter Section */
        .filter-section {{
            background: #F1F5F9;
            padding: 1rem;
            border-radius: 0.5rem;
            margin-bottom: 1.5rem;
            border: 1px solid var(--border);
        }}
        
        .filter-title {{
            font-size: 0.9rem;
            font-weight: 600;
            margin-bottom: 0.5rem;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }}
        
        .filter-controls {{
            display: flex;
            flex-wrap: wrap;
            gap: 1rem;
            align-items: center;
        }}
        
        .level-check {{
            display: flex;
            align-items: center;
            gap: 0.25rem;
            font-size: 0.9rem;
            cursor: pointer;
        }}
        
        select.level-select {{
            padding: 0.25rem 0.5rem;
            border-radius: 0.25rem;
            border: 1px solid #ccc;
        }}

        /* Stats Grid */
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(100px, 1fr));
            gap: 0.75rem;
            margin-bottom: 2rem;
        }}

        .stat-card {{
            background: var(--surface);
            padding: 0.75rem;
            border-radius: 0.5rem;
            box-shadow: 0 1px 2px rgba(0,0,0,0.05);
            text-align: center;
            border-top: 4px solid transparent;
            opacity: 1;
            transition: opacity 0.3s;
        }}
        
        .stat-card.hidden {{
            opacity: 0.3;
        }}

        .stat-val {{ font-size: 1.25rem; font-weight: 700; display: block; }}
        .stat-label {{ font-size: 0.75rem; color: var(--text-secondary); }}

        .stat-card.b1 {{ border-color: var(--c-b1); color: var(--c-b1); }}
        .stat-card.b2 {{ border-color: var(--c-b2); color: var(--c-b2); }}
        .stat-card.b3 {{ border-color: var(--c-b3); color: var(--c-b3); }}
        .stat-card.b4 {{ border-color: var(--c-b4); color: var(--c-b4); }}
        .stat-card.b5 {{ border-color: var(--c-b5); color: var(--c-b5); }}
        .stat-card.b6 {{ border-color: var(--c-b6); color: var(--c-b6); }}
        .stat-card.unknown {{ border-color: var(--c-unknown); color: var(--text-secondary); }}

        .tabs {{
            display: flex;
            border-bottom: 1px solid var(--border);
            margin-bottom: 1.5rem;
            background: var(--surface);
            border-radius: 0.5rem 0.5rem 0 0;
            padding: 0 1rem;
        }}

        .tab {{
            padding: 1rem;
            cursor: pointer;
            color: var(--text-secondary);
            font-weight: 500;
            border-bottom: 2px solid transparent;
        }}

        .tab.active {{
            color: var(--primary);
            border-color: var(--primary);
        }}

        .tab-content {{ display: none; }}
        .tab-content.active {{ display: block; }}

        .vocab-group {{
            background: var(--surface);
            border-radius: 0.5rem;
            padding: 1.5rem;
            margin-bottom: 1.5rem;
            box-shadow: 0 1px 2px rgba(0,0,0,0.05);
        }}

        .group-header {{
            font-size: 1.1rem;
            font-weight: 700;
            margin-bottom: 1rem;
            padding-bottom: 0.5rem;
            border-bottom: 1px solid var(--border);
            display: flex;
            justify-content: space-between;
        }}

        .word-list {{
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
        }}

        .word-tag {{
            padding: 0.25rem 0.75rem;
            border-radius: 99px;
            font-size: 0.9rem;
            background: #F1F5F9;
            color: var(--text-main);
            display: inline-flex;
            align-items: center;
        }}
        
        .word-tag .lesson {{
            font-size: 0.7rem;
            opacity: 0.7;
            margin-left: 6px;
            padding-left: 6px;
            border-left: 1px solid rgba(0,0,0,0.1);
        }}

        .word-tag.b1 {{ background: #ECFDF5; color: #065F46; }}
        .word-tag.b2 {{ background: #EFF6FF; color: #1E40AF; }}
        .word-tag.b3 {{ background: #F5F3FF; color: #5B21B6; }}
        .word-tag.b4 {{ background: #FEF3C7; color: #B45309; }}
        .word-tag.b5 {{ background: #FEE2E2; color: #B91C1C; }}
        .word-tag.b6 {{ background: #FCE7F3; color: #BE185D; }}
        .word-tag.unknown {{ background: #F1F5F9; color: #475569; }}

        /* Highlighted Text Mode */
        .highlight-view {{
            line-height: 2;
            font-size: 1.15rem;
            white-space: pre-wrap;
            color: #333;
        }}
        
        .h-word {{
            padding: 0 2px;
            border-radius: 3px;
        }}
        .h-word.ignored {{
            background-color: transparent !important;
            border-bottom: none !important;
            color: inherit !important;
        }}
        
        .bg-b1 {{ background-color: rgba(16, 185, 129, 0.2); border-bottom: 2px solid var(--c-b1); }}
        .bg-b2 {{ background-color: rgba(59, 130, 246, 0.2); border-bottom: 2px solid var(--c-b2); }}
        .bg-b3 {{ background-color: rgba(139, 92, 246, 0.2); border-bottom: 2px solid var(--c-b3); }}
        .bg-b4 {{ background-color: rgba(245, 158, 11, 0.2); border-bottom: 2px solid var(--c-b4); }}
        .bg-b5 {{ background-color: rgba(239, 68, 68, 0.2); border-bottom: 2px solid var(--c-b5); }}
        .bg-b6 {{ background-color: rgba(236, 72, 153, 0.2); border-bottom: 2px solid var(--c-b6); }}
        .bg-unknown {{ border-bottom: 2px dotted var(--c-unknown); background-color: rgba(148, 163, 184, 0.1); }}
        
        .copy-btn {{
            font-size: 0.8rem;
            padding: 4px 8px;
            background:white; 
            border:1px solid #ccc; 
            color:#333;
            cursor:pointer;
            border-radius: 4px;
        }}
        .copy-btn:hover {{ background: #f0f0f0; }}
        
        .copy-all-btn {{
            margin-top: 1rem;
            padding: 10px;
            width: 100%;
            background: #334155;
            color: white;
            border:none;
            border-radius: 5px;
            cursor: pointer;
        }}
        .copy-all-btn:hover {{ background: #1e293b; }}

        .table-view {{
            width: 100%;
            border-collapse: collapse;
            font-size: 0.95rem;
        }}
        .table-view th, .table-view td {{
            padding: 8px 12px;
            border-bottom: 1px solid #eee;
            text-align: left;
        }}
        .table-view th {{
            color: #666;
            font-weight: 600;
            background: #fafafa;
        }}
        .table-view tr:last-child td {{ border-bottom: none; }}

        /* Responsive Design */
        @media (max-width: 900px) {{
            body {{
                height: auto;
                overflow-y: auto; /* Enable window scrolling on mobile */
            }}
            
            main {{
                flex-direction: column;
                overflow: visible;
                height: auto;
            }}

            .input-panel {{
                width: 100%;
                height: auto;
                min-height: 300px;
                border-right: none;
                border-bottom: 1px solid var(--border);
                flex: none;
                padding: 1rem;
            }}

            textarea {{
                min-height: 150px;
                font-size: 16px; /* Prevent iOS zoom */
            }}

            .analysis-panel {{
                width: 100%;
                height: auto;
                overflow-y: visible;
                flex: none;
                padding: 1rem;
            }}

            header {{
                padding: 1rem;
            }}
        }}

        @media (max-width: 600px) {{
            header {{
                flex-direction: column;
                align-items: flex-start;
                gap: 0.5rem;
            }}
            
            .action-bar {{
                flex-direction: column;
                gap: 0.5rem;
            }}
            
            .action-bar button {{
                width: 100%;
                padding: 0.8rem; /* Larger touch target */
            }}

            .filter-controls {{
                flex-direction: column;
                align-items: flex-start;
                gap: 1rem;
            }}
            
            .level-check {{
                display: flex;
                padding: 0.5rem 0; /* Easy to tap */
                width: 100%; /* Full width tap area */
            }}

            select.level-select {{
                width: 100%;
                padding: 0.6rem;
                margin-top: 0.25rem;
                font-size: 1rem;
            }}
            
            .stats-grid {{
                grid-template-columns: 1fr 1fr; /* 2 columns on mobile */
            }}
            
            .tab {{
                padding: 0.8rem 0.5rem;
                font-size: 0.9rem;
            }}
            
            .copy-all-btn {{
                padding: 12px; /* Easy tap */
            }}
        }}

    </style>
</head>
<body>

<header>
    <h1>來學華語 - 文章詞彙分析器</h1>
    <div style="font-size: 0.9rem; color: #666;">Analysis Tool</div>
</header>

<main>
    <div class="input-panel">
        <div class="panel-title">
            <span>輸入文章</span>
            <button class="secondary" onclick="clearText()" style="padding: 0.4rem 0.8rem; font-size: 0.8rem;">清空</button>
        </div>
        <textarea id="inputText" placeholder="請在此貼上中文文章..."></textarea>
        <div class="action-bar">
            <button onclick="analyzeText()">開始分析 Analysis</button>
            <button class="secondary" onclick="loadExample()">載入範例 Example</button>
        </div>
    </div>

    <div class="analysis-panel">
        <div id="welcomeState" style="text-align: center; padding-top: 5rem; color: #94A3B8;">
            <svg width="64" height="64" fill="none" stroke="currentColor" viewBox="0 0 24 24" style="margin: 0 auto 1rem;"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"></path></svg>
            <p>請在左側輸入文章並點擊分析</p>
        </div>

        <div id="resultState" style="display: none;">
            
            <!-- Filters -->
            <div class="filter-section">
                <div class="filter-title">
                    <svg width="16" height="16" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 4a1 1 0 011-1h16a1 1 0 011 1v2.586a1 1 0 01-.293.707l-6.414 6.414a1 1 0 00-.293.707V17l-4 4v-6.586a1 1 0 00-.293-.707L3.293 7.293A1 1 0 013 6.586V4z"></path></svg>
                    <span>篩選設定 Filter</span>
                </div>
                <div class="filter-controls">
                    <div>
                        <label for="thresholdLevel">假設學生等級 (Hide below): </label>
                        <select id="thresholdLevel" class="level-select" onchange="applyFilters()">
                            <option value="None">無 (Show All)</option>
                            <option value="B1">已學過 B1 (Hide B1)</option>
                            <option value="B2">已學過 B2 (Hide B1-B2)</option>
                            <option value="B3">已學過 B3 (Hide B1-B3)</option>
                            <option value="B4">已學過 B4 (Hide B1-B4)</option>
                            <option value="B5">已學過 B5 (Hide B1-B5)</option>
                        </select>
                    </div>
                    <div style="border-left: 1px solid #ccc; padding-left: 1rem; margin-left: 0.5rem; display:flex; gap: 0.8rem; align-items:center;">
                        <span style="font-size:0.85rem; font-weight:bold; color:#666;">顯示 Display:</span>
                        <label class="level-check"><input type="checkbox" checked value="B1" onchange="toggleManualFilter()"> B1</label>
                        <label class="level-check"><input type="checkbox" checked value="B2" onchange="toggleManualFilter()"> B2</label>
                        <label class="level-check"><input type="checkbox" checked value="B3" onchange="toggleManualFilter()"> B3</label>
                        <label class="level-check"><input type="checkbox" checked value="B4" onchange="toggleManualFilter()"> B4</label>
                        <label class="level-check"><input type="checkbox" checked value="B5" onchange="toggleManualFilter()"> B5</label>
                        <label class="level-check"><input type="checkbox" checked value="B6" onchange="toggleManualFilter()"> B6</label>
                        <label class="level-check"><input type="checkbox" checked value="Unknown" onchange="toggleManualFilter()"> Unknown</label>
                    </div>
                </div>
            </div>

            <div class="stats-grid" id="statsGrid">
                <!-- JS injected stats -->
            </div>

            <div class="tabs">
                <div class="tab active" onclick="switchTab('table')">生詞表 (List View)</div>
                <div class="tab" onclick="switchTab('list')">詞彙標籤 (Tags)</div>
                <div class="tab" onclick="switchTab('text')">文章標記 (Updates Text)</div>
            </div>
            
            <!-- Tab 2: Table List -->
            <div id="tab-table" class="tab-content active">
                <button class="copy-all-btn" onclick="copyAllVisible()">複製目前顯示的所有詞彙 (Copy All Visible)</button>
                <div id="vocabTableContainer" style="margin-top: 1rem;">
                    <!-- JS Injected -->
                </div>
            </div>

            <!-- Tab 1: Tags -->
            <div id="tab-list" class="tab-content">
                <div id="vocabListContainer"> 
                    <!-- JS injected -->
                </div>
            </div>

            <!-- Tab 3: Text -->
            <div id="tab-text" class="tab-content">
                <div class="vocab-group">
                    <div class="highlight-view" id="highlightedText"></div>
                </div>
            </div>
        </div>
    </div>
</main>

<script>
    // Embedded Vocabulary Data
    const vocabDb = {js_vocab_data};
    let currentResults = null;
    let allTokens = [];

    // Helper: Simple text segmentation for Chinese
    let segmenter;
    try {{
        segmenter = new Intl.Segmenter('zh-TW', {{ granularity: 'word' }});
    }} catch (e) {{
        console.warn("Intl.Segmenter not supported, falling back to simple regex.");
    }}

    function loadExample() {{
        document.getElementById('inputText').value = "王先生覺得這件衣服很適合他，但是價格有點貴。他問店員有沒有打折，店員說如果是會員可以打九折。";
    }}

    function clearText() {{
        document.getElementById('inputText').value = '';
        document.getElementById('inputText').focus();
    }}

    function switchTab(tabName) {{
        document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
        const tab = Array.from(document.querySelectorAll('.tab')).find(t => t.innerText.includes('View') ? t.getAttribute('onclick').includes(tabName) : t.getAttribute('onclick').includes(tabName));
        if(tab) tab.classList.add('active');
        
        document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
        document.getElementById(`tab-${{tabName}}`).classList.add('active');
    }}

    function analyzeText() {{
        const text = document.getElementById('inputText').value.trim();
        if (!text) return;

        // Reset UI
        document.getElementById('welcomeState').style.display = 'none';
        document.getElementById('resultState').style.display = 'block';

        // 1. Tokenize
        let tokens = [];
        if (segmenter) {{
            const segments = segmenter.segment(text);
            for (const seg of segments) {{
               tokens.push({{ term: seg.segment, isWordLike: seg.isWordLike }});
            }}
        }} else {{
            tokens = text.split('').map(c => ({{ term: c, isWordLike: /[\u4e00-\u9fa5]/.test(c) }}));
        }}
        allTokens = tokens; // Store for re-rendering text

        // 2. Analyze
        const results = {{
            'B1': [], 'B2': [], 'B3': [], 'B4': [], 'B5': [], 'B6': [], 'Unknown': [], 'Other': []
        }};
        
        const uniqueWords = new Set();
        
        tokens.forEach(token => {{
            const word = token.term;
            // Filter logic
            const isWord = token.isWordLike || /[\u4e00-\u9fa5a-zA-Z]/.test(word);
            
            if (isWord && !/^[\d\s\p{{P}}]+$/u.test(word)) {{
                let info = vocabDb[word];
                let level = 'Unknown';
                
                if (info) {{
                    level = info.level;
                }} else {{
                    // Treat as Unknown
                }}
                
                if (!uniqueWords.has(word)) {{
                    if (!results[level]) results[level] = [];
                    results[level].push({{ word, ...(info || {{ level:'Unknown', lesson:'' }}) }});
                    uniqueWords.add(word);
                }}
            }}
        }});
        
        currentResults = results;
        applyFilters();
    }}

    function applyFilters() {{
        if(!currentResults) return;

        // 1. Determine active levels based on dropdown or manual checks
        const threshold = document.getElementById('thresholdLevel').value;
        const levels = ['B1', 'B2', 'B3', 'B4', 'B5', 'B6', 'Unknown'];
        
        // Auto-check boxes based on threshold
        let hideLevels = [];
        if (threshold === 'B1') hideLevels = ['B1'];
        if (threshold === 'B2') hideLevels = ['B1', 'B2'];
        if (threshold === 'B3') hideLevels = ['B1', 'B2', 'B3'];
        if (threshold === 'B4') hideLevels = ['B1', 'B2', 'B3', 'B4'];
        if (threshold === 'B5') hideLevels = ['B1', 'B2', 'B3', 'B4', 'B5'];

        // Update checkboxes visually
        levels.forEach(lvl => {{
            const cb = document.querySelector(`input[value="${{lvl}}"]`);
            if(cb) {{
               cb.checked = !hideLevels.includes(lvl);
            }}
        }});

        renderAll();
    }}
    
    function toggleManualFilter() {{
        // When user manually clicks a checkbox, reset dropdown to 'Custom' (or just ignore it)
        // Ideally we might set dropdown to 'None' or keep as is?
        // For now, we just re-render based on checkboxes.
        document.getElementById('thresholdLevel').value = 'None'; 
        renderAll();
    }}

    function renderAll() {{
        const activeLevels = [];
        document.querySelectorAll('.level-check input').forEach(cb => {{
            if(cb.checked) activeLevels.push(cb.value);
        }});
        
        renderStats(currentResults, activeLevels);
        renderLists(currentResults, activeLevels);
        renderTableList(currentResults, activeLevels);
        renderHighlightText(allTokens, activeLevels);
    }}

    function renderStats(results, activeLevels) {{
        const grid = document.getElementById('statsGrid');
        grid.innerHTML = '';
        
        const allLevels = ['B1', 'B2', 'B3', 'B4', 'B5', 'B6', 'Unknown'];
        
        allLevels.forEach(lvl => {{
            const count = results[lvl] ? results[lvl].length : 0;
            const label = lvl === 'Unknown' ? '未收錄 (Unknown)' : `Book ${{lvl.replace('B','')}}`;
            const isHidden = !activeLevels.includes(lvl);
            
            grid.innerHTML += `
                <div class="stat-card ${{lvl.toLowerCase()}} ${{isHidden ? 'hidden' : ''}}">
                    <span class="stat-val">${{count}}</span>
                    <span class="stat-label">${{label}}</span>
                </div>
            `;
        }});
    }}

    function renderHighlightText(tokens, activeLevels) {{
        let html = '';
        tokens.forEach(token => {{
            const word = token.term;
            
            // Check vocab
            let info = vocabDb[word];
            let level = 'None';
            
            // Heuristic to detect if it's a "word" worth checking
            const isWordChar = /[\u4e00-\u9fa5a-zA-Z]/.test(word);
            
            if (info) {{
                level = info.level;
            }} else if (token.isWordLike && !/^[\d\s\p{{P}}]+$/u.test(word) && isWordChar) {{
                level = 'Unknown';
            }}
            
            // Check if this level is active
            const isActive = activeLevels.includes(level);
            
            if (level !== 'None' && isActive) {{
                 let cssClass = level === 'Unknown' ? 'bg-unknown' : `bg-${{level.toLowerCase()}}`;
                 let title = info ? info.full_code : 'Unknown';
                 html += `<span class="h-word ${{cssClass}}" title="${{title}}">${{word}}</span>`;
            }} else {{
                // Plain text or ignored level
                 html += `<span class="h-word ignored">${{word}}</span>`;
            }}
        }});
        document.getElementById('highlightedText').innerHTML = html;
    }}

    function renderLists(results, activeLevels) {{
        const container = document.getElementById('vocabListContainer');
        container.innerHTML = '';
        
        activeLevels.forEach(lvl => {{
            const words = results[lvl];
            if (words && words.length > 0) {{
                const isUnknown = lvl === 'Unknown';
                const levelTitle = isUnknown ? '未收錄詞彙 (Not in DB)' : `Book ${{lvl.replace('B', '')}} (${{lvl}} Level)`;
                const badgeClass = isUnknown ? 'unknown' : lvl.toLowerCase();
                
                let wordsHtml = '';
                words.forEach(w => {{
                    const lessonTag = w.lesson ? `<span class="lesson">${{w.lesson}}</span>` : '';
                    wordsHtml += `<span class="word-tag ${{badgeClass}}">${{w.word}}${{lessonTag}}</span>`;
                }});

                container.innerHTML += `
                    <div class="vocab-group">
                        <div class="group-header">
                            <span>${{levelTitle}}</span>
                            <span style="font-size:0.9rem; color:#999">${{words.length}} words</span>
                        </div>
                        <div class="word-list">
                            ${{wordsHtml}}
                        </div>
                    </div>
                `;
            }}
        }});
        if(container.innerHTML === '') container.innerHTML = '<div style="padding:2rem;color:#999;text-align:center">No vocabulary selected to display.</div>';
    }}
    
    function renderTableList(results, activeLevels) {{
        const container = document.getElementById('vocabTableContainer');
        container.innerHTML = '';
        
        activeLevels.forEach(lvl => {{
            const words = results[lvl];
            if (words && words.length > 0) {{
                const isUnknown = lvl === 'Unknown';
                const levelDisplay = isUnknown ? 'Unknown' : lvl;
                const levelTitle = isUnknown ? '未收錄 (Unknown)' : `Book ${{lvl.replace('B', '')}}`;
                
                // Build text for copy
                const textList = words.map(w => w.word).join('\\n');
                
                let rows = '';
                words.forEach(w => {{
                    const lesson = w.lesson || '-';
                    rows += `<tr><td>${{w.word}}</td><td>${{lesson}}</td><td>${{levelDisplay}}</td></tr>`;
                }});

                container.innerHTML += `
                    <div class="vocab-group">
                        <div class="group-header">
                            <span>${{levelTitle}} 生詞表</span>
                            <button class="copy-btn" onclick="copyToClipboard(this)">複製列表 Copy List</button>
                            <div style="display:none;" class="raw-list">${{textList}}</div>
                        </div>
                        <table class="table-view">
                            <thead>
                                <tr>
                                    <th style="width: 40%">詞彙 Word</th>
                                    <th style="width: 30%">出處 Lesson</th>
                                    <th style="width: 30%">等級 Level</th>
                                </tr>
                            </thead>
                            <tbody>
                                ${{rows}}
                            </tbody>
                        </table>
                    </div>
                `;
            }}
        }});
        if(container.innerHTML === '') container.innerHTML = '<div style="padding:2rem;color:#999;text-align:center">No vocabulary selected to display.</div>';
    }}
    
    function copyToClipboard(btn) {{
        const rawList = btn.parentElement.querySelector('.raw-list').innerText;
        navigator.clipboard.writeText(rawList).then(() => {{
            const originalText = btn.innerText;
            btn.innerText = '已複製! Copied!';
            setTimeout(() => {{ btn.innerText = originalText; }}, 2000);
        }}).catch(err => {{
            console.error('Failed to copy text: ', err);
            alert("Copy failed");
        }});
    }}

    function copyAllVisible() {{
        let allText = "";
        document.querySelectorAll('.raw-list').forEach(div => {{
            allText += div.innerText + "\\n";
        }});
        
        if(!allText.trim()) return;
        
        navigator.clipboard.writeText(allText).then(() => {{
            const btn = document.querySelector('.copy-all-btn');
            const originalText = btn.innerText;
            btn.innerText = '所有顯示詞彙已複製! Copied All!';
            setTimeout(() => {{ btn.innerText = originalText; }}, 2000);
        }});
    }}
</script>

</body>
</html>
"""
    
    with open(OUTPUT_HTML, 'w', encoding='utf-8') as f:
        f.write(html_template)
    print(f"Succeesfully created {OUTPUT_HTML}")

if __name__ == "__main__":
    generate_html()
