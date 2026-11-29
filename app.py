import streamlit as st
import random
import time
from datetime import datetime
import streamlit.components.v1 as components

# ---------------- CONFIG ----------------
TOTAL_ROUNDS = 5
ENCODING_SECONDS = 12
MIN_ITEMS = 3
MAX_ITEMS = 5
TTS_LANG = "zh-HK"

# ---------------- GLOBAL STYLES ----------------
st.set_page_config(page_title="香港街坊記憶王 Hong Kong Memory Game", page_icon="🧠", layout="wide")

st.markdown("""
<style>
    html, body, [class*="css"] { font-size: 26px !important; color: #111111 !important; }
    h1 { font-size: 52px !important; font-weight: 800 !important; color: #111 !important; }
    h2 { font-size: 42px !important; font-weight: 800 !important; color: #111 !important; }
    h3 { font-size: 36px !important; font-weight: 800 !important; color: #111 !important; }
    p, label, .stMarkdown, .stText {
        font-size: 28px !important; color: #111111 !important; font-weight: 600 !important;
    }
    div[role="radiogroup"] label {
        font-size: 30px !important; font-weight: 700 !important;
        padding: 16px 22px !important; border: 4px solid #333 !important;
        border-radius: 14px !important; margin-bottom: 14px !important;
        background: #FFFFFF !important; color: #111 !important;
    }
    .stButton > button {
        font-size: 30px !important; font-weight: 800 !important;
        padding: 20px 28px !important; border-radius: 16px !important;
        background-color: #0D47A1 !important; color: #FFFFFF !important;
        border: 4px solid #0D47A1 !important; min-height: 70px !important;
    }
    .stButton > button:hover { background-color: #1565C0 !important; color: #FFFFFF !important; }
    section[data-testid="stSidebar"] * { font-size: 24px !important; color: #111 !important; font-weight: 700 !important; }
    
    div[data-testid="stCheckbox"] label {
        font-size: 30px !important; font-weight: 800 !important; color: #111 !important;
        padding: 16px 18px !important; border: 4px solid #333 !important;
        border-radius: 14px !important; background: #FFFFFF !important;
        margin-bottom: 12px !important; display: block !important;
        line-height: 1.4 !important;
    }
    .phase-header {
        text-align: center; font-size: 34px; font-weight: 800;
        padding: 14px; border-radius: 12px; margin-bottom: 20px;
        background: #EDE7F6; color: #311B92; border: 4px solid #4527A0;
    }
    .item-box {
        text-align: center; background: #FFFFFF; border: 4px solid #0D47A1;
        border-radius: 16px; padding: 24px 10px; margin-top: 16px;
    }
    .item-zh { font-size: 46px; font-weight: 800; color: #111; }
    .item-en { font-size: 22px; font-weight: 600; color: #555; margin-top: 6px; }
</style>
""", unsafe_allow_html=True)

# ---------------- THEMED CONTENT ----------------
HK_THEMES = {
    "食物 Food": {
        "recall_prompt_zh": "頭先你食咗啲咩？",
        "recall_prompt_en": "What did you eat just now?",
        "banner_emoji": "🍞",
        "items": [
            {"zh": "菠蘿油",   "en": "Pineapple Bun", "emoji": "🍍"},
            {"zh": "蛋撻",     "en": "Egg Tart",      "emoji": "🥚"},
            {"zh": "絲襪奶茶", "en": "Milk Tea",       "emoji": "🧋"},
            {"zh": "西多士",   "en": "French Toast",  "emoji": "🍞"},
            {"zh": "燒賣",     "en": "Siu Mai",       "emoji": "🥟"},
            {"zh": "魚蛋",     "en": "Fish Ball",     "emoji": "🐟"},
            {"zh": "雞蛋仔",   "en": "Egg Waffle",    "emoji": "🧇"},
        ],
    },
    "物件 Objects": {
        "recall_prompt_zh": "頭先你見到啲咩物件？",
        "recall_prompt_en": "What objects did you see just now?",
        "banner_emoji": "🛍️",
        "items": [
            {"zh": "紅白藍袋", "en": "Red White Blue Bag", "emoji": "🛍️"},
            {"zh": "電車",     "en": "Tram",               "emoji": "🚋"},
            {"zh": "雪糕車",   "en": "Ice Cream Truck",    "emoji": "🚚"},
            {"zh": "麻雀",     "en": "Mahjong",            "emoji": "🀄"},
            {"zh": "月餅盒",   "en": "Mooncake Box",       "emoji": "🥮"},
            {"zh": "風車",     "en": "Pinwheel",           "emoji": "🎡"},
        ],
    },
    "地方 Places": {
        "recall_prompt_zh": "頭先我哋去咗邊度？",
        "recall_prompt_en": "Where did we go just now?",
        "banner_emoji": "🏙️",
        "items": [
            {"zh": "茶餐廳",   "en": "Cha Chaan Teng",  "emoji": "🍽️"},
            {"zh": "冰室",     "en": "Bing Sutt",       "emoji": "🧊"},
            {"zh": "士多",     "en": "Store",           "emoji": "🏪"},
            {"zh": "天星小輪", "en": "Star Ferry",      "emoji": "⛴️"},
            {"zh": "大排檔",   "en": "Dai Pai Dong",    "emoji": "🍜"},
            {"zh": "街市",     "en": "Wet Market",      "emoji": "🥬"},
        ],
    },
}

INTERFERENCE_QUESTIONS = [
    {"q_zh": "天空是什麼顏色？",         "q_en": "What colour is the sky?",
     "options": [{"zh": "藍色", "en": "Blue",  "emoji": "🔵"},
                 {"zh": "紅色", "en": "Red",   "emoji": "🔴"},
                 {"zh": "綠色", "en": "Green", "emoji": "🟢"}]},
    {"q_zh": "一日有幾多個鐘？",         "q_en": "How many hours in a day?",
     "options": [{"zh": "12個", "en": "12 hours", "emoji": "🕛"},
                 {"zh": "24個", "en": "24 hours", "emoji": "🕛"},
                 {"zh": "48個", "en": "48 hours", "emoji": "🕛"}]},
    {"q_zh": "香港的士通常係咩顏色？",   "q_en": "What colour are HK taxis usually?",
     "options": [{"zh": "紅色", "en": "Red",  "emoji": "🔴"},
                 {"zh": "黃色", "en": "Yellow","emoji": "🟡"},
                 {"zh": "藍色", "en": "Blue",  "emoji": "🔵"}]},
    {"q_zh": "以下邊樣係生果？",         "q_en": "Which one is a fruit?",
     "options": [{"zh": "蘋果", "en": "Apple",     "emoji": "🍎"},
                 {"zh": "菜心", "en": "Choy Sum",  "emoji": "🥬"},
                 {"zh": "豬肉", "en": "Pork",      "emoji": "🥩"}]},
    {"q_zh": "農曆新年會食咩？",         "q_en": "What do we eat at Lunar New Year?",
     "options": [{"zh": "月餅", "en": "Mooncake",       "emoji": "🥮"},
                 {"zh": "年糕", "en": "Rice Cake",      "emoji": "🍡"},
                 {"zh": "糭",   "en": "Rice Dumpling",  "emoji": "🍙"}]},
    {"q_zh": "香港邊樣交通工具係喺海行？","q_en": "Which HK transport goes on the sea?",
     "options": [{"zh": "巴士",     "en": "Bus",        "emoji": "🚌"},
                 {"zh": "地鐵",     "en": "MTR",        "emoji": "🚇"},
                 {"zh": "渡海小輪", "en": "Ferry",      "emoji": "⛴️"}]},
]

# ---------------- NARRATOR ----------------
def speak(text):
    safe_text = text.replace("'", "\\'").replace("\n", " ")
    js = f"""
    <script>
    (function() {{
        if ('speechSynthesis' in window) {{
            window.speechSynthesis.cancel();
            var msg = new SpeechSynthesisUtterance('{safe_text}');
            msg.lang = '{TTS_LANG}';
            msg.rate = 0.85;
            window.speechSynthesis.speak(msg);
        }}
    }})();
    </script>
    """
    components.html(js, height=0)

# ---------------- STATE ----------------
def init_game():
    defaults = {
        "phase": "welcome",
        "round_num": 1,
        "items_count": 3,
        "current_theme_key": None,
        "items_to_remember": [],
        "interference": None,
        "results": [],
        "start_time": None,
        "seen_themes": [],
        "encoding_start_ts": None,
        "interference_start_ts": None,
        "recall_options": [],
        "narration_done_round": None,
        "narration_done_int": None,
        "narration_done_recall": None,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

def pick_theme():
    keys = list(HK_THEMES.keys())
    if st.session_state.seen_themes:
        last = st.session_state.seen_themes[-1]
        choices = [k for k in keys if k != last] or keys
    else:
        choices = keys
    return random.choice(choices)

def generate_items(theme_key, count):
    pool = HK_THEMES[theme_key]["items"]
    return random.sample(pool, min(count, len(pool)))

def pick_interference():
    return random.choice(INTERFERENCE_QUESTIONS)

def elapsed_seconds():
    if st.session_state.start_time is None:
        return 0
    return int((datetime.now() - st.session_state.start_time).total_seconds())

def start_round():
    theme_key = pick_theme()
    st.session_state.current_theme_key = theme_key
    st.session_state.seen_themes.append(theme_key)
    st.session_state.items_to_remember = generate_items(theme_key, st.session_state.items_count)
    st.session_state.interference = pick_interference()
    st.session_state.encoding_start_ts = time.time()
    st.session_state.recall_options = []
    st.session_state.narration_done_round = None
    st.session_state.narration_done_int = None
    st.session_state.narration_done_recall = None
    st.session_state.phase = "encoding"

def build_recall_options(theme_key, correct_zh_names):
    pool = HK_THEMES[theme_key]["items"]
    same_theme_pool = [it for it in pool if it["zh"] not in correct_zh_names]
    distractors = random.sample(same_theme_pool, min(2, len(same_theme_pool)))
    correct_items = [it for it in pool if it["zh"] in correct_zh_names]
    options = correct_items + distractors
    random.shuffle(options)
    return options

# ---------------- APP ----------------
init_game()

st.markdown("<h1>🧠 香港街坊記憶王</h1>", unsafe_allow_html=True)
st.markdown("<p style='font-size:24px; color:#555;'>Hong Kong Neighbourhood Memory King</p>", unsafe_allow_html=True)
st.markdown("<p>一個 10 分鐘嘅記憶小遊戲，幫你輕鬆訓練記性。<br>"
            "<span style='font-size:22px; color:#555;'>A 10-minute memory game to help train your memory.</span></p>",
            unsafe_allow_html=True)

with st.sidebar:
    st.markdown("<h2>進度 Progress</h2>", unsafe_allow_html=True)
    st.markdown(f"<p>第幾關 Round：<b>{st.session_state.round_num} / {TOTAL_ROUNDS}</b></p>", unsafe_allow_html=True)
    st.markdown(f"<p>已用時間 Time：<b>{elapsed_seconds() // 60} 分 {elapsed_seconds() % 60} 秒</b></p>", unsafe_allow_html=True)
    st.progress(min(st.session_state.round_num / TOTAL_ROUNDS, 1.0))
    if st.button("重新開始 Restart"):
        for k in list(st.session_state.keys()):
            del st.session_state[k]
        st.rerun()

# ---------------- WELCOME ----------------
if st.session_state.phase == "welcome":
    st.markdown("<h2>👋 你好！歡迎嚟玩記憶小遊戲</h2>", unsafe_allow_html=True)
    st.markdown("<p style='font-size:22px; color:#555;'>Hello! Welcome to the memory game.</p>", unsafe_allow_html=True)
    st.markdown("""
    <p style='font-size:30px; line-height:1.9;'>
    <b>玩法好簡單：</b><br>
    1. 睇幾樣嘢，請記住佢哋。<br>
    2. 然後答一條簡單問題。<br>
    3. 最後揀返頭先見到嘅嘢。<br><br>
    總共玩 <b>5 關</b>，大約 <b>10 分鐘</b>。慢慢玩，唔使緊張 😊
    </p>
    <p style='font-size:22px; color:#555; line-height:1.7;'>
    <b>How to play:</b><br>
    1. Look at a few items and remember them.<br>
    2. Answer a simple question.<br>
    3. Pick the items you saw.<br><br>
    5 rounds, about 10 minutes. Take your time 😊
    </p>
    """, unsafe_allow_html=True)
    if st.button("開始遊戲 Start", type="primary", use_container_width=True):
        st.session_state.start_time = datetime.now()
        start_round()
        st.rerun()

# ---------------- ENCODING ----------------
elif st.session_state.phase == "encoding":
    if not st.session_state.items_to_remember:
        start_round()

    theme_key = st.session_state.current_theme_key
    theme = HK_THEMES[theme_key]

    st.markdown(
        f"<div class='phase-header'>"
        f"{theme['banner_emoji']} 第 {st.session_state.round_num} 關：記憶時間<br>"
        f"<span style='font-size:24px;'>Round {st.session_state.round_num}: Remember</span></div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<p style='font-size:34px; font-weight:800; color:#111;'>請記住以下呢幾樣嘢：</p>"
        "<p style='font-size:22px; color:#555;'>Please remember these items:</p>",
        unsafe_allow_html=True,
    )

    names_text = "、".join(it["zh"] for it in st.session_state.items_to_remember)
    if st.session_state.narration_done_round != st.session_state.round_num:
        speak("請記住：" + names_text)
        st.session_state.narration_done_round = st.session_state.round_num

    if st.button("🔊 再聽一次 Listen Again", key=f"replay_enc_{st.session_state.round_num}", use_container_width=True):
        speak("請記住：" + names_text)

    items = st.session_state.items_to_remember
    cols = st.columns(len(items))
    for i, item in enumerate(items):
        with cols[i]:
            st.markdown(
                f"<div class='item-box'>"
                f"<div style='font-size:56px;'>{item['emoji']}</div>"
                f"<div class='item-zh'>{item['zh']}</div>"
                f"<div class='item-en'>{item['en']}</div>"
                f"</div>",
                unsafe_allow_html=True,
            )

    # --- TIMER LOGIC ---
    elapsed_enc = time.time() - st.session_state.encoding_start_ts
    remaining = max(0, int(ENCODING_SECONDS - elapsed_enc))

    # "Go" button — user can press this even before the timer runs out
    if st.button("下一步 Next", key=f"go_enc_{st.session_state.round_num}", type="primary", use_container_width=True):
        st.session_state.interference_start_ts = time.time() # Start the interference timer
        st.session_state.phase = "interference"
        st.rerun()

    # Auto-advance if time is up
    if remaining > 0:
        # We don't show the timer, just wait 1 sec and re-run to check again
        time.sleep(1)
        st.rerun()
    else:
        st.session_state.interference_start_ts = time.time() # Start the interference timer
        st.session_state.phase = "interference"
        st.rerun()

# ---------------- INTERFERENCE ----------------
elif st.session_state.phase == "interference":
    st.markdown(
        "<div class='phase-header'>☕ 休息時間：答條輕鬆問題<br>"
        "<span style='font-size:24px;'>Break Time: Answer a Simple Question</span></div>",
        unsafe_allow_html=True,
    )
    q = st.session_state.interference
    st.markdown(
        f"<p style='font-size:36px; font-weight:800; color:#111; "
        f"background:#E3F2FD; padding:22px; border-radius:12px; "
        f"border:4px solid #1565C0;'>{q['q_zh']}<br>"
        f"<span style='font-size:22px; color:#555; font-weight:600;'>{q['q_en']}</span></p>",
        unsafe_allow_html=True,
    )

    if st.session_state.narration_done_int != st.session_state.round_num:
        speak(q["q_zh"])
        st.session_state.narration_done_int = st.session_state.round_num

    if st.button("🔊 再聽一次 Listen Again", key=f"replay_int_{st.session_state.round_num}", use_container_width=True):
        speak(q["q_zh"])

    option_labels = [f"{opt['emoji']} {opt['zh']} / {opt['en']}" for opt in q["options"]]
    st.radio("請選擇 Please choose：", option_labels, index=None, key=f"int_{st.session_state.round_num}")

    # --- INTERFERENCE TIMER ---
    # Base 5 seconds, +2 seconds per round
    required_time = 5 + ((st.session_state.round_num - 1) * 2)
    elapsed_int = time.time() - st.session_state.interference_start_ts
    remaining_int = max(0, int(required_time - elapsed_int))

    if remaining_int > 0:
        st.info(f"⏱️ 請稍等… 仲有 {remaining_int} 秒先可以撳下一步。(Please wait {remaining_int}s before proceeding.)")
        time.sleep(1)
        st.rerun()
    else:
        if st.button("下一步 Next", type="primary", use_container_width=True):
            st.session_state.phase = "recall"
            st.rerun()

# ---------------- RECALL ----------------
elif st.session_state.phase == "recall":
    theme_key = st.session_state.current_theme_key
    theme = HK_THEMES[theme_key]

    st.markdown(
        "<div class='phase-header'>🤔 回憶時間<br>"
        "<span style='font-size:24px;'>Recall Time</span></div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"<p style='font-size:42px; font-weight:800; color:#111; "
        f"background:#FFF3E0; padding:22px; border-radius:12px; "
        f"border:4px solid #E65100;'>{theme['recall_prompt_zh']}<br>"
        f"<span style='font-size:24px; color:#555; font-weight:600;'>{theme['recall_prompt_en']}</span></p>",
        unsafe_allow_html=True,
    )

    if st.session_state.narration_done_recall != st.session_state.round_num:
        speak(theme["recall_prompt_zh"])
        st.session_state.narration_done_recall = st.session_state.round_num

    if st.button("🔊 再聽一次 Listen Again", key=f"replay_recall_{st.session_state.round_num}", use_container_width=True):
        speak(theme["recall_prompt_zh"])

    st.markdown(
        "<p style='font-size:32px; font-weight:800; color:#111;'>"
        "請揀返頭先見到嘅嘢（可以揀多過一個）：</p>"
        "<p style='font-size:22px; color:#555;'>Pick the items you saw (you may pick more than one):</p>",
        unsafe_allow_html=True,
    )

    correct_zh_names = [it["zh"] for it in st.session_state.items_to_remember]
    if not st.session_state.recall_options:
        st.session_state.recall_options = build_recall_options(theme_key, correct_zh_names)
    options = st.session_state.recall_options

    selected_now = []
    cols = st.columns(2)
    for idx, opt in enumerate(options):
        with cols[idx % 2]:
            label = f"{opt['emoji']} {opt['zh']} / {opt['en']}"
            checked = st.checkbox(
                label,
                key=f"recall_pick_{st.session_state.round_num}_{opt['zh']}",
            )
            if checked:
                selected_now.append(opt["zh"])

    st.write("")
    if st.button("完成今關 Finish Round", type="primary", use_container_width=True):
        st.session_state.results.append({
            "round": st.session_state.round_num,
            "theme": theme_key,
            "showed": [it["zh"] for it in st.session_state.items_to_remember],
            "selected": list(selected_now),
        })

        if st.session_state.round_num >= TOTAL_ROUNDS:
            st.session_state.phase = "summary"
        else:
            correct_count = len(set(selected_now) & set(correct_zh_names))
            ratio = correct_count / len(correct_zh_names) if correct_zh_names else 0
            if ratio >= 0.8:
                st.session_state.items_count = min(MAX_ITEMS, st.session_state.items_count + 1)
            elif ratio <= 0.4:
                st.session_state.items_count = max(MIN_ITEMS, st.session_state.items_count - 1)

            st.session_state.round_num += 1
            st.session_state.items_to_remember = []
            st.session_state.recall_options = []
            st.session_state.phase = "encoding"
            start_round()
        st.rerun()

# ---------------- SUMMARY ----------------
elif st.session_state.phase == "summary":
    total_secs = elapsed_seconds()
    st.balloons()
    st.markdown("<h2>🎉 完成啦！多謝你玩呢個遊戲</h2>", unsafe_allow_html=True)
    st.markdown("<p style='font-size:22px; color:#555;'>Well done! Thank you for playing.</p>", unsafe_allow_html=True)
    st.markdown(
        f"<p style='font-size:32px; font-weight:700; color:#111;'>"
        f"今次用咗 <b>{total_secs // 60} 分 {total_secs % 60} 秒</b>，"
        f"共玩咗 <b>{TOTAL_ROUNDS} 關</b>。</p>"
        f"<p style='font-size:22px; color:#555;'>"
        f"Time used: <b>{total_secs // 60}m {total_secs % 60}s</b>, "
        f"<b>{TOTAL_ROUNDS}</b> rounds completed.</p>",
        unsafe_allow_html=True,
    )

    st.markdown("<p style='font-size:32px; font-weight:800; color:#111;'>每關 recap (Round Recap)：</p>", unsafe_allow_html=True)
    for r in st.session_state.results:
        st.markdown(
            f"<div style='font-size:26px; font-weight:700; color:#111; "
            f"background:#F5F5F5; padding:14px; border-radius:10px; "
            f"border:3px solid #555; margin-bottom:10px;'>"
            f"<b>第 {r['round']} 關 Round {r['round']}（{r['theme']}）</b><br>"
            f"關卡內容 Items shown：{'、'.join(r['showed'])}<br>"
            f"長者揀咗 Items selected：{'、'.join(r['selected']) if r['selected'] else '（無揀 None）'}"
            f"</div>",
            unsafe_allow_html=True,
        )

    st.info("呢版畀照顧者睇嘅，睇完可以繼續。This page is for the caregiver.")

    if st.button("再玩一次 Play Again", type="primary", use_container_width=True):
        for k in list(st.session_state.keys()):
            del st.session_state[k]
        st.rerun()
