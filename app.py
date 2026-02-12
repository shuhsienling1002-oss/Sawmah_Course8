import streamlit as st
import streamlit.components.v1 as components
import random
import re
import time
from gtts import gTTS
from io import BytesIO

# --- 0. 系統配置 (System Configuration) ---
st.set_page_config(
    page_title="O Kakarayan - 天氣觀測", 
    page_icon="🌤️", 
    layout="centered"
)

# --- 1. 資料庫 (第 8 課：O Kakarayan) ---
VOCAB_MAP = {
    "masamaan": "怎麼樣", "ko": "主格標記", "romi'ad": "天氣/日子", 
    "anini": "今天/現在", "cidal": "太陽/晴天", "fangcal": "好/美", 
    "nika": "但是", "ma'orad": "下雨", "i": "在(時間)", 
    "nacila": "昨天", "masi'enaw": "冷", "to": "已經/變了", 
    "maolah": "喜歡", "kako": "我", "fa'edetay": "熱的", 
    "a": "連接詞", "fa'edet": "熱", "orad": "雨"
}

VOCABULARY = [
    {"amis": "masamaan", "zh": "怎麼樣", "emoji": "❓", "root": "samaan", "root_zh": "樣子"},
    {"amis": "romi'ad", "zh": "天氣/日子", "emoji": "📅", "root": "romi'ad", "root_zh": "日子"},
    {"amis": "cidal", "zh": "太陽/晴天", "emoji": "☀️", "root": "cidal", "root_zh": "太陽"},
    {"amis": "ma'orad", "zh": "下雨", "emoji": "🌧️", "root": "orad", "root_zh": "雨"},
    {"amis": "masi'enaw", "zh": "冷", "emoji": "🥶", "root": "si'enaw", "root_zh": "冷"},
    {"amis": "fa'edetay", "zh": "熱的", "emoji": "🥵", "root": "fa'edet", "root_zh": "熱"},
    {"amis": "nacila", "zh": "昨天", "emoji": "⏮️", "root": "nacila", "root_zh": "昨天"},
    {"amis": "anini", "zh": "今天/現在", "emoji": "👇", "root": "anini", "root_zh": "現在"},
    {"amis": "fangcal", "zh": "好/美", "emoji": "✨", "root": "fangcal", "root_zh": "美"},
    {"amis": "to", "zh": "已經/變了(語氣詞)", "emoji": "🔄", "root": "to", "root_zh": "變化"},
]

SENTENCES = [
    {
        "amis": "Masamaan ko romi'ad anini?", 
        "zh": "今天天氣怎麼樣？", 
        "note": """
        <br><b>Masamaan</b>：怎麼樣 (詢問狀態)。
        <br><b>romi'ad</b>：天氣 (原意為日子)。
        <br><b>用途</b>：最標準的天氣問候語。"""
    },
    {
        "amis": "Cidal anini, fangcal ko romi'ad.", 
        "zh": "今天出太陽，天氣很好。", 
        "note": """
        <br><b>Cidal</b>：出太陽 (名詞作動詞用)。
        <br><b>fangcal</b>：好/美好。
        <br><b>結構</b>：直接用自然名詞 <i>Cidal</i> 表示天氣狀態。"""
    },
    {
        "amis": "Nika, ma'orad i nacila.", 
        "zh": "但是，昨天下了雨。", 
        "note": """
        <br><b>Nika</b>：但是。
        <br><b>ma'orad</b>：下雨 (<i>ma-</i> 自然現象)。
        <br><b>i nacila</b>：在昨天 (過去時間標記)。"""
    },
    {
        "amis": "Masi'enaw to anini.", 
        "zh": "現在變冷了。", 
        "note": """
        <br><b>Masi'enaw</b>：冷 (狀態)。
        <br><b>to</b>：已經/變了 (重要！表示狀態改變)。
        <br><b>語意</b>：強調與之前不同，變冷了。"""
    },
    {
        "amis": "Maolah kako to fa'edetay a romi'ad.", 
        "zh": "我喜歡炎熱的天氣。", 
        "note": """
        <br><b>Maolah</b>：喜歡。
        <br><b>fa'edetay</b>：熱的 (<i>-ay</i> 形容詞化)。
        <br><b>結構</b>：<i>fa'edet</i> (熱) + <i>-ay</i> 修飾 <i>romi'ad</i>。"""
    }
]

STORY_DATA = [
    {"amis": "Masamaan ko romi'ad anini?", "zh": "今天天氣怎麼樣？"},
    {"amis": "Cidal anini, fangcal ko romi'ad.", "zh": "今天出太陽，天氣很好。"},
    {"amis": "Nika, ma'orad i nacila.", "zh": "但是，昨天下了雨。"},
    {"amis": "Masi'enaw to anini.", "zh": "現在變冷了。"},
    {"amis": "Maolah kako to fa'edetay a romi'ad.", "zh": "我喜歡炎熱的天氣。"}
]

# --- 2. 視覺系統 (CSS 注入 - Atmospheric Blue Theme) ---
st.markdown("""
    <style>
    /* 引入 Quicksand (圓潤/天氣感) 和 Noto Sans TC */
    @import url('https://fonts.googleapis.com/css2?family=Quicksand:wght@400;600;700&family=Noto+Sans+TC:wght@300;500;700&display=swap');
    
    /* 背景：雲朵白 */
    .stApp { background-color: #E1F5FE; color: #37474F; font-family: 'Noto Sans TC', sans-serif; }
    
    /* 頭部：藍天風格 */
    .header-container { 
        background: linear-gradient(135deg, #29B6F6 0%, #039BE5 100%); 
        border-radius: 20px; 
        padding: 30px; 
        text-align: center; 
        margin-bottom: 30px; 
        box-shadow: 0 10px 25px rgba(3, 155, 229, 0.3);
        position: relative;
        overflow: hidden;
    }
    
    /* 裝飾性太陽 */
    .header-container::after {
        content: '☀️';
        position: absolute;
        top: -20px;
        right: -20px;
        font-size: 100px;
        opacity: 0.2;
    }
    
    .main-title { 
        font-family: 'Quicksand', sans-serif; 
        color: #FFFFFF; 
        font-size: 42px; 
        font-weight: 700;
        margin-bottom: 5px; 
        text-shadow: 1px 1px 2px rgba(0,0,0,0.1);
    }
    
    .sub-title { 
        color: #E1F5FE; 
        font-size: 16px; 
        font-family: 'Quicksand', sans-serif;
        background: rgba(255, 255, 255, 0.2);
        padding: 5px 15px;
        border-radius: 20px;
        display: inline-block;
        backdrop-filter: blur(5px);
    }
    
    /* Tab 樣式：輕盈圓角 */
    .stTabs [data-baseweb="tab"] { 
        color: #78909C !important; 
        font-family: 'Quicksand', sans-serif;
        font-size: 18px;
        font-weight: 600;
    }
    .stTabs [aria-selected="true"] { 
        border-bottom: 4px solid #29B6F6 !important; 
        color: #039BE5 !important; 
    }
    
    /* 按鈕：天空藍 */
    .stButton>button { 
        border: none !important; 
        background: #29B6F6 !important; 
        color: #FFFFFF !important; 
        font-family: 'Quicksand', sans-serif !important;
        font-size: 18px !important;
        font-weight: 700 !important;
        width: 100%; 
        border-radius: 12px; 
        transition: 0.3s; 
        box-shadow: 0 4px 6px rgba(41, 182, 246, 0.3);
    }
    .stButton>button:hover { 
        background: #039BE5 !important; 
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(3, 155, 229, 0.4);
    }
    
    /* 測驗卡片：浮動雲朵 */
    .quiz-card { 
        background: #FFFFFF; 
        border: 1px solid #B3E5FC; 
        padding: 25px; 
        border-radius: 15px; 
        margin-bottom: 20px; 
        box-shadow: 0 8px 16px rgba(179, 229, 252, 0.4);
    }
    .quiz-tag { 
        background: #FFCA28; 
        color: #FFF; 
        padding: 4px 12px; 
        border-radius: 20px; 
        font-weight: bold; 
        font-size: 14px; 
        margin-right: 10px; 
        font-family: 'Quicksand', sans-serif;
        text-shadow: 0 1px 1px rgba(0,0,0,0.1);
    }
    
    /* 翻譯區塊：氣象報告風格 */
    .zh-translation-block {
        background: #F1F8E9; /* 淺綠，象徵地面 */
        border-left: 5px solid #81C784;
        padding: 20px;
        margin-top: 0px; 
        border-radius: 0 10px 10px 0;
        color: #558B2F;
        font-size: 16px;
        line-height: 2.0;
        font-family: 'Noto Sans TC', monospace;
    }
    </style>
    """, unsafe_allow_html=True)

# --- 3. 核心技術：沙盒渲染引擎 (v9.8 - Atmosphere Edition) ---
def get_html_card(item, type="word"):
    pt = "100px" if type == "full_amis_block" else "80px"
    mt = "-40px" if type == "full_amis_block" else "-30px" 

    style_block = f"""<style>
        @import url('https://fonts.googleapis.com/css2?family=Quicksand:wght@400;600;700&family=Noto+Sans+TC:wght@300;500;700&display=swap');
        body {{ background-color: transparent; color: #37474F; font-family: 'Noto Sans TC', sans-serif; margin: 0; padding: 5px; padding-top: {pt}; overflow-x: hidden; }}
        
        /* 互動單字：虛線雲朵底線 */
        .interactive-word {{ position: relative; display: inline-block; border-bottom: 2px dashed #29B6F6; cursor: pointer; margin: 0 3px; color: #0277BD; transition: 0.3s; font-size: 19px; font-weight: 500; }}
        .interactive-word:hover {{ color: #FFCA28; border-bottom: 2px solid #FFCA28; }}
        
        .interactive-word .tooltip-text {{ visibility: hidden; min-width: 80px; background-color: #E1F5FE; color: #0277BD; text-align: center; border: 2px solid #29B6F6; border-radius: 12px; padding: 8px; position: absolute; z-index: 100; bottom: 145%; left: 50%; transform: translateX(-50%); opacity: 0; transition: opacity 0.3s; font-size: 14px; white-space: nowrap; box-shadow: 0 4px 10px rgba(41, 182, 246, 0.2); font-family: 'Quicksand', sans-serif; font-weight: 700; }}
        .interactive-word:hover .tooltip-text {{ visibility: visible; opacity: 1; }}
        
        .play-btn-inline {{ background: #29B6F6; border: none; color: #FFF; border-radius: 50%; width: 28px; height: 28px; cursor: pointer; margin-left: 8px; display: inline-flex; align-items: center; justify-content: center; font-size: 14px; transition: 0.3s; vertical-align: middle; box-shadow: 0 2px 4px rgba(41, 182, 246, 0.3); }}
        .play-btn-inline:hover {{ background: #FFCA28; transform: scale(1.1); }}
        
        /* 單字卡樣式 - 圓角卡片 */
        .word-card-static {{ background: #FFFFFF; border: 1px solid #E1F5FE; border-left: 6px solid #FFCA28; padding: 15px; border-radius: 12px; display: flex; justify-content: space-between; align-items: center; margin-top: {mt}; height: 100px; box-sizing: border-box; box-shadow: 0 4px 8px rgba(0,0,0,0.05); }}
        .wc-root-tag {{ font-size: 12px; background: #FFF9C4; color: #FBC02D; padding: 3px 8px; border-radius: 8px; font-weight: bold; margin-right: 5px; font-family: 'Quicksand', sans-serif; }}
        .wc-amis {{ color: #0277BD; font-size: 26px; font-weight: 700; margin: 2px 0; font-family: 'Quicksand', sans-serif; }}
        .wc-zh {{ color: #78909C; font-size: 16px; }}
        .play-btn-large {{ background: #E1F5FE; border: 2px solid #29B6F6; color: #29B6F6; border-radius: 50%; width: 42px; height: 42px; cursor: pointer; font-size: 20px; transition: 0.2s; }}
        .play-btn-large:hover {{ background: #29B6F6; color: #FFF; }}
        
        .amis-full-block {{ line-height: 2.2; font-size: 18px; margin-top: {mt}; }}
        .sentence-row {{ margin-bottom: 12px; display: block; }}
    </style>
    <script>
        function speak(text) {{ window.speechSynthesis.cancel(); var msg = new SpeechSynthesisUtterance(); msg.text = text; msg.lang = 'id-ID'; msg.rate = 0.9; window.speechSynthesis.speak(msg); }}
    </script>"""

    header = f"<!DOCTYPE html><html><head>{style_block}</head><body>"
    body = ""
    
    if type == "word":
        v = item
        body = f"""<div class="word-card-static">
            <div>
                <div style="margin-bottom:5px;"><span class="wc-root-tag">ROOT: {v['root']}</span> <span style="font-size:12px; color:#B0BEC5;">({v['root_zh']})</span></div>
                <div class="wc-amis">{v['emoji']} {v['amis']}</div>
                <div class="wc-zh">{v['zh']}</div>
            </div>
            <button class="play-btn-large" onclick="speak('{v['amis'].replace("'", "\\'")}')">🔊</button>
        </div>"""

    elif type == "full_amis_block": 
        all_sentences_html = []
        for sentence_data in item:
            s_amis = sentence_data['amis']
            words = s_amis.split()
            parts = []
            for w in words:
                clean_word = re.sub(r"[^\w']", "", w).lower()
                translation = VOCAB_MAP.get(clean_word, "")
                js_word = clean_word.replace("'", "\\'") 
                
                if translation:
                    chunk = f'<span class="interactive-word" onclick="speak(\'{js_word}\')">{w}<span class="tooltip-text">{translation}</span></span>'
                else:
                    chunk = f'<span class="interactive-word" onclick="speak(\'{js_word}\')">{w}</span>'
                parts.append(chunk)
            
            full_amis_js = s_amis.replace("'", "\\'")
            sentence_html = f"""
            <div class="sentence-row">
                {' '.join(parts)}
                <button class="play-btn-inline" onclick="speak('{full_amis_js}')" title="播放此句">🔊</button>
            </div>
            """
            all_sentences_html.append(sentence_html)
            
        body = f"""<div class="amis-full-block">{''.join(all_sentences_html)}</div>"""
    
    elif type == "sentence": 
        s = item
        words = s['amis'].split()
        parts = []
        for w in words:
            clean_word = re.sub(r"[^\w']", "", w).lower()
            translation = VOCAB_MAP.get(clean_word, "")
            js_word = clean_word.replace("'", "\\'") 
            
            if translation:
                chunk = f'<span class="interactive-word" onclick="speak(\'{js_word}\')">{w}<span class="tooltip-text">{translation}</span></span>'
            else:
                chunk = f'<span class="interactive-word" onclick="speak(\'{js_word}\')">{w}</span>'
            parts.append(chunk)
            
        full_js = s['amis'].replace("'", "\\'")
        body = f'<div style="font-size: 18px; line-height: 1.6; margin-top: {mt};">{" ".join(parts)}</div><button style="margin-top:10px; background:#FFCA28; border:none; color:#37474F; padding:6px 15px; border-radius:20px; cursor:pointer; font-family:Quicksand; font-weight:700; box-shadow: 0 2px 4px rgba(0,0,0,0.1);" onclick="speak(`{full_js}`)">▶ 播放整句</button>'

    return header + body + "</body></html>"

# --- 4. 測驗生成引擎 ---
def generate_quiz():
    questions = []
    
    # 1. 聽音辨義
    q1 = random.choice(VOCABULARY)
    q1_opts = [q1['amis']] + [v['amis'] for v in random.sample([x for x in VOCABULARY if x != q1], 2)]
    random.shuffle(q1_opts)
    questions.append({"type": "listen", "tag": "🎧 聽音辨義", "text": "請聽語音，選擇正確的單字", "audio": q1['amis'], "correct": q1['amis'], "options": q1_opts})
    
    # 2. 中翻阿
    q2 = random.choice(VOCABULARY)
    q2_opts = [q2['amis']] + [v['amis'] for v in random.sample([x for x in VOCABULARY if x != q2], 2)]
    random.shuffle(q2_opts)
    questions.append({"type": "trans", "tag": "🧩 中翻阿", "text": f"請選擇「<span style='color:#29B6F6'>{q2['zh']}</span>」的阿美語", "correct": q2['amis'], "options": q2_opts})
    
    # 3. 阿翻中
    q3 = random.choice(VOCABULARY)
    q3_opts = [q3['zh']] + [v['zh'] for v in random.sample([x for x in VOCABULARY if x != q3], 2)]
    random.shuffle(q3_opts)
    questions.append({"type": "trans_a2z", "tag": "🔄 阿翻中", "text": f"單字 <span style='color:#29B6F6'>{q3['amis']}</span> 的意思是？", "correct": q3['zh'], "options": q3_opts})

    # 4. 詞根偵探
    q4 = random.choice(VOCABULARY)
    other_roots = list(set([v['root'] for v in VOCABULARY if v['root'] != q4['root']]))
    if len(other_roots) < 2: other_roots += ["roma", "lalan", "cidal"]
    q4_opts = [q4['root']] + random.sample(other_roots, 2)
    random.shuffle(q4_opts)
    questions.append({"type": "root", "tag": "🧬 詞根偵探", "text": f"單字 <span style='color:#29B6F6'>{q4['amis']}</span> 的詞根是？", "correct": q4['root'], "options": q4_opts, "note": f"詞根意思：{q4['root_zh']}"})
    
    # 5. 語感聽解
    q5 = random.choice(STORY_DATA)
    questions.append({"type": "listen_sent", "tag": "🔊 語感聽解", "text": "請聽句子，選擇正確的中文翻譯", "audio": q5['amis'], "correct": q5['zh'], "options": [q5['zh']] + [s['zh'] for s in random.sample([x for x in STORY_DATA if x != q5], 2)]})

    # 6. 句型翻譯
    q6 = random.choice(STORY_DATA)
    q6_opts = [q6['amis']] + [s['amis'] for s in random.sample([x for x in STORY_DATA if x != q6], 2)]
    random.shuffle(q6_opts)
    questions.append({"type": "sent_trans", "tag": "📝 句型翻譯", "text": f"請選擇中文「<span style='color:#29B6F6'>{q6['zh']}</span>」對應的阿美語", "correct": q6['amis'], "options": q6_opts})

    # 7. 克漏字
    q7 = random.choice(STORY_DATA)
    words = q7['amis'].split()
    valid_indices = []
    for i, w in enumerate(words):
        clean_w = re.sub(r"[^\w']", "", w).lower()
        if clean_w in VOCAB_MAP:
            valid_indices.append(i)
    
    if valid_indices:
        target_idx = random.choice(valid_indices)
        target_raw = words[target_idx]
        target_clean = re.sub(r"[^\w']", "", target_raw).lower()
        
        words_display = words[:]
        words_display[target_idx] = "______"
        q_text = " ".join(words_display)
        
        correct_ans = target_clean
        distractors = [k for k in VOCAB_MAP.keys() if k != correct_ans and len(k) > 2]
        if len(distractors) < 2: distractors += ["kako", "ira"]
        opts = [correct_ans] + random.sample(distractors, 2)
        random.shuffle(opts)
        
        questions.append({"type": "cloze", "tag": "🕳️ 文法克漏字", "text": f"請填空：<br><span style='color:#0277BD; font-size:18px;'>{q_text}</span><br><span style='color:#78909C; font-size:14px;'>{q7['zh']}</span>", "correct": correct_ans, "options": opts})
    else:
        questions.append(questions[0]) 

    questions.append(random.choice(questions[:4])) 
    random.shuffle(questions)
    return questions

def play_audio_backend(text):
    try:
        tts = gTTS(text=text, lang='id'); fp = BytesIO(); tts.write_to_fp(fp); st.audio(fp, format='audio/mp3')
    except: pass

# --- 5. UI 呈現層 ---
st.markdown("""
<div class="header-container">
    <h1 class="main-title">O Kakarayan</h1>
    <div class="sub-title">第 8 課：天氣觀測</div>
    <div style="font-size: 12px; margin-top:10px; color:#E1F5FE; font-family: 'Quicksand', sans-serif;">Code-CRF v6.4 | Theme: Atmospheric Blue</div>
</div>
""", unsafe_allow_html=True)

tab1, tab2, tab3, tab4 = st.tabs([
    "🌤️ 互動課文", 
    "🌡️ 核心單字", 
    "🧬 句型解析", 
    "⚔️ 實戰測驗"
])

with tab1:
    st.markdown("### // 文章閱讀")
    st.caption("👆 點擊單字可聽發音並查看翻譯")
    
    st.markdown("""<div style="background:#FFFFFF; padding:10px; border: 2px solid #E1F5FE; border-radius:12px;">""", unsafe_allow_html=True)
    components.html(get_html_card(STORY_DATA, type="full_amis_block"), height=400, scrolling=True)
    st.markdown("</div>", unsafe_allow_html=True)

    zh_content = "<br>".join([item['zh'] for item in STORY_DATA])
    st.markdown(f"""
    <div class="zh-translation-block">
        {zh_content}
    </div>
    """, unsafe_allow_html=True)

with tab2:
    st.markdown("### // 單字與詞根")
    for v in VOCABULARY:
        components.html(get_html_card(v, type="word"), height=150)

with tab3:
    st.markdown("### // 語法結構分析")
    for s in SENTENCES:
        st.markdown("""<div style="background:#FFFFFF; padding:15px; border:1px dashed #29B6F6; border-radius: 12px; margin-bottom:15px;">""", unsafe_allow_html=True)
        components.html(get_html_card(s, type="sentence"), height=160)
        st.markdown(f"""
        <div style="color:#0277BD; font-size:16px; margin-bottom:10px; border-top:1px solid #E1F5FE; padding-top:10px;">{s['zh']}</div>
        <div style="color:#546E7A; font-size:14px; line-height:1.8; border-top:1px dashed #E1F5FE; padding-top:5px;"><span style="color:#FFCA28; font-family:Quicksand; font-weight:bold;">ANALYSIS:</span> {s.get('note', '')}</div>
        </div>
        """, unsafe_allow_html=True)

with tab4:
    if 'quiz_questions' not in st.session_state:
        st.session_state.quiz_questions = generate_quiz()
        st.session_state.quiz_step = 0; st.session_state.quiz_score = 0
    
    if st.session_state.quiz_step < len(st.session_state.quiz_questions):
        q = st.session_state.quiz_questions[st.session_state.quiz_step]
        st.markdown(f"""<div class="quiz-card"><div style="margin-bottom:10px;"><span class="quiz-tag">{q['tag']}</span> <span style="color:#78909C;">Q{st.session_state.quiz_step + 1}</span></div><div style="font-size:18px; color:#37474F; margin-bottom:10px;">{q['text']}</div></div>""", unsafe_allow_html=True)
        if 'audio' in q: play_audio_backend(q['audio'])
        opts = q['options']; cols = st.columns(min(len(opts), 3))
        for i, opt in enumerate(opts):
            with cols[i % 3]:
                if st.button(opt, key=f"q_{st.session_state.quiz_step}_{i}"):
                    if opt.lower() == q['correct'].lower():
                        st.success("✅ 正確 (Correct)"); st.session_state.quiz_score += 1
                    else:
                        st.error(f"❌ 錯誤 - 正解: {q['correct']}"); 
                        if 'note' in q: st.info(q['note'])
                    time.sleep(1.5); st.session_state.quiz_step += 1; st.rerun()
    else:
        st.markdown(f"""<div style="text-align:center; padding:30px; border:4px solid #29B6F6; border-radius:15px; background:#FFFFFF;"><h2 style="color:#29B6F6; font-family:Quicksand;">MISSION COMPLETE</h2><p style="font-size:20px; color:#37474F;">得分: {st.session_state.quiz_score} / {len(st.session_state.quiz_questions)}</p></div>""", unsafe_allow_html=True)
        if st.button("🔄 重新挑戰 (Reboot)"): del st.session_state.quiz_questions; st.rerun()

st.markdown("---")
st.caption("Powered by Code-CRF v6.4 | Architecture: Chief Architect")
