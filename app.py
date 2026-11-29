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
TTS_LANG = "zh-HK"   # Cantonese (Hong Kong)

# ---------------- GLOBAL STYLES (bigger + higher contrast) ----------------
st.set_page_config(page_title="香港街坊記憶王", page_icon="🧠", layout="wide")

st.markdown("""
<style>
    html, body, [class*="css"] {
        font-size: 26px !important;
        color: #111111 !important;
    }
    h1 { font-size: 52px !important; font-weight: 800 !important; color: #111 !important; }
    h2 { font-size: 42px !important; font-weight: 800 !important; color: #111 !important; }
    h3 { font-size: 36px !important; font-weight: 800 !important; color: #111 !important; }
    p, label, .stMarkdown, .stText {
        font-size: 28px !important;
        color: #111111 !important;
        font-weight: 600 !important;
    }
    div[role="radiogroup"] label {
        font-size: 30px !important;
        font-weight: 700 !important;
        padding: 16px 22px !important;
        border: 4px solid #333 !important;
        border-radius: 14px !important;
        margin-bottom: 14px !important;
        background: #FFFFFF !important;
        color: #111 !important;
    }
    .stButton > button {
        font-size: 30px !important;
        font-weight: 800 !important;
        padding: 20px 28px !important;
        border-radius: 16px !important;
        background-color: #0D47A1 !important;
        color: #FFFFFF !important;
        border: 4px solid #0D47A1 !important;
        min-height: 70px !important;
    }
    .stButton > button:hover {
        background-color: #1565C0 !important;
        color: #FFFFFF !important;
    }
    section[data-testid="stSidebar"] * {
        font-size: 24px !important;
        color: #111 !important;
        font-weight: 700 !important;
    }
    /* Checkbox labels bigger */
    div[data-testid="stCheckbox"] label {
        font-size: 32px !important;
        font-weight: 800 !important;
        color: #111 !important;
        padding: 14px 18px !important;
        border: 4px solid #333 !important;
        border-radius: 14px !important;
        background: #FFFFFF !important;
        margin-bottom: 12px !important;
        display: block !important;
    }
</style>
""", unsafe_allow_html=True)

# ---------------- THEMED CONTENT (words only) ----------------
HK_THEMES = {
    "食物": {
        "recall_prompt": "頭先你食咗啲咩？",
        "banner_emoji": "🍞",
        "items": ["菠蘿油", "蛋撻", "絲襪奶茶", "西多士", "燒賣", "魚蛋", "雞蛋仔"],
    },
    "物件": {
        "recall_prompt": "頭先你見到啲咩物件？",
        "banner_emoji": "🛍️",
        "items": ["紅白藍袋", "電車", "雪糕車", "麻雀", "月餅盒", "風車"],
    },
    "地方": {
        "recall_prompt": "頭先我哋去咗邊度？",
        "banner_emoji": "🏙️",
        "items": ["茶餐廳", "冰室", "士多", "天星小輪", "大排檔", "街市"],
    },
}

INTERFERENCE_QUESTIONS = [
    {"q": "天空是什麼顏色？",         "options": ["藍色", "紅色", "綠色"], "ans": "藍色"},
    {"q": "一日有幾多個鐘？",         "options": ["12個", "24個", "48個"], "ans": "24個"},
    {"q": "香港的士通常係咩顏色？",   "options": ["紅色", "黃色", "藍色"], "ans": "紅色"},
    {"q": "以下邊樣係生果？",         "options": ["蘋果", "菜心", "豬肉"], "ans": "蘋果"},
    {"q": "農曆新年會食咩？",         "options": ["月餅", "年糕", "糭"],   "ans": "年糕"},
    {"q": "香港邊樣交通工具係喺海行？","options": ["巴士", "地鐵", "渡海小輪"], "ans": "渡海小輪"},
]

# ---------------- NARRATOR (browser built-in voice) ----------------
def speak(text):
    """Use browser's built-in speech synthesis. No external packages needed."""
    safe_text = text.replace("'", "\\'").replace("\n", " ")
    js = f"""
    <script>
        (function() {{
            if ('speechSynthesis' in window) {{
                window.speechSynthesis.cancel();
                var msg = new SpeechSynthesisUtterance('{safe_text}');
                msg.lang = '{TTS_LANG}';
                msg.rate = 0.85;
                msg.pitch = 1.0;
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
        "display_time": ENCODING_SECONDS,
        "interference": None,
        "results": [],
        "start_time": None,
        "seen_themes": [],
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
    st.session_state.narration_done_round = None
    st.session_state.narration_done_int = None
    st.session_state.narration_done_recall = None
    st.session_state.phase = "encoding"

# ---------------- APP ----------------
init_game()

st.markdown("<h1>🧠 香港街坊記憶王</h1>", unsafe_allow_html=True)
st.markdown("<p>一個 10 分鐘嘅記憶小遊戲，幫你輕鬆訓練記性。</p>", unsafe_allow_html=True)

# Sidebar progress
with st.sidebar:
    st.markdown("<h2>進度</h2>", unsafe_allow_html=True)
    st.markdown(f"<p>第幾關：<b>{st.session_state.round_num} / {TOTAL_ROUNDS}</b></p>", unsafe_allow_html=True)
    st.markdown(f"<p>已用時間：<b>{elapsed_seconds() // 60} 分 {elapsed_seconds() % 60} 秒</b></p>", unsafe_allow_html=True)
    st.progress(min(st.session_state.round_num / TOTAL_ROUNDS, 1.0))
    if st.button("重新開始"):
        for k in list(st.session_state.keys()):
            del st.session_state[k]
        st.rerun()

# ---------------- WELCOME ----------------
if st.session_state.phase == "welcome":
    st.markdown("<h2>👋 你好！歡迎嚟玩記憶小遊戲</h2>", unsafe_allow_html=True)
    st.markdown("""
    <p style='font-size:30px; line-height:1.9;'>
    <b>玩法好簡單：</b><br>
    1. 睇幾樣嘢，請記住佢哋。<br>
    2. 然後答一條簡單問題。<br>
    3. 最後揀返頭先見到嘅嘢。<br><br>
    總共玩 <b>5 關</b>，大約 <b>10 分鐘</b>。慢慢玩，唔使緊張 😊
    </p>
    """, unsafe_allow_html=True)
    if st.button("開始遊戲", type="primary", use_container_width=True):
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
        f"<div style='text-align:center; font-size:40px; font-weight:800; padding:20px; "
        f"background:#FFF8E1; color:#111; border:4px solid #F9A825; border-radius:14px; "
        f"margin-bottom:22px;'>"
        f"{theme['banner_emoji']} 第 {st.session_state.round_num} 關：{theme_key}篇</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<p style='font-size:34px; font-weight:800; color:#111;'>請記住以下呢幾樣嘢：</p>",
        unsafe_allow_html=True,
    )

    # Narrator once
    names_text = "、".join(st.session_state.items_to_remember)
    if st.session_state.narration_done_round != st.session_state.round_num:
        speak("請記住：" + names_text)
        st.session_state.narration_done_round = st.session_state.round_num

    if st.button("🔊 再聽一次", key=f"replay_enc_{st.session_state.round_num}", use_container_width=True):
        speak("請記住：" + names_text)

    # Show items as BIG words in columns
    items = st.session_state.items_to_remember
    cols = st.columns(len(items))
    for i, name in enumerate(items):
        with cols[i]:
            st.markdown(
                f"<div style='text-align:center; font-size:48px; font-weight:800; "
                f"color:#111; background:#FFFFFF; border:4px solid #0D47A1; "
                f"border-radius:16px; padding:30px 10px; margin-top:16px;'>"
                f"{name}</div>",
                unsafe_allow_html=True,
            )

    # Countdown
    placeholder = st.empty()
    for s in range(st.session_state.display_time, 0, -1):
        placeholder.markdown(
            f"<div style='text-align:center; font-size:38px; font-weight:800; "
            f"color:#B71C1C; padding:14px;'>⏱️ 仲有 {s} 秒…</div>",
            unsafe_allow_html=True,
        )
        time.sleep(1)
    placeholder.empty()
    st.session_state.phase = "interference"
    st.rerun()

# ---------------- INTERFERENCE ----------------
elif st.session_state.phase == "interference":
    st.markdown(
        "<p style='font-size:40px; font-weight:800; color:#111;'>"
        "☕ 中場休息：答條輕鬆問題</p>",
        unsafe_allow_html=True,
    )
    q = st.session_state.interference
    st.markdown(
        f"<p style='font-size:36px; font-weight:800; color:#111; "
        f"background:#E3F2FD; padding:22px; border-radius:12px; "
        f"border:4px solid #1565C0;'>{q['q']}</p>",
        unsafe_allow_html=True,
    )

    if st.session_state.narration_done_int != st.session_state.round_num:
        speak(q["q"])
        st.session_state.narration_done_int = st.session_state.round_num

    if st.button("🔊 再聽一次", key=f"replay_int_{st.session_state.round_num}", use_container_width=True):
        speak(q["q"])

    choice = st.radio(
        "請選擇：", q["options"], index=None,
        key=f"int_{st.session_state.round_num}",
    )

    if st.button("下一步", type="primary", use_container_width=True):
        with st.spinner("準備下一題…"):
            time.sleep(1)
        st.session_state.phase = "recall"
        st.rerun()

# ---------------- RECALL (Option A: tap items from pool) ----------------
elif st.session_state.phase == "recall":
    theme_key = st.session_state.current_theme_key
    theme = HK_THEMES[theme_key]
    prompt = theme["recall_prompt"]

    st.markdown(
        f"<p style='font-size:42px; font-weight:800; color:#111; "
        f"background:#FFF3E0; padding:22px; border-radius:12px; "
        f"border:4px solid #E65100;'>🤔 {prompt}</p>",
        unsafe_allow_html=True,
    )

    if st.session_state.narration_done_recall != st.session_state.round_num:
        speak(prompt)
        st.session_state.narration_done_recall = st.session_state.round_num

    if st.button("🔊 再聽一次", key=f"replay_recall_{st.session_state.round_num}", use_container_width=True):
        speak(prompt)

    st.markdown(
        "<p style='font-size:32px; font-weight:800; color:#111;'>"
        "請揀返頭先見到嘅嘢（可以揀多過一個）：</p>",
        unsafe_allow_html=True,
    )

    # Build the option pool (words only)
    correct_names = st.session_state.items_to_remember
    same_theme_pool = [it for it in theme["items"] if it not in correct_names]
    distractors = random.sample(same_theme_pool, min(3, len(same_theme_pool)))
    options = correct_names + distractors
    random.shuffle(options)

    selected_now = []
    cols = st.columns(2)
    for idx, opt in enumerate(options):
        with cols[idx % 2]:
            checked = st.checkbox(
                opt,
                key=f"recall_pick_{st.session_state.round_num}_{opt}",
            )
            if checked:
                selected_now.append(opt)

    st.write("")
    if st.button("完成今關", type="primary", use_container_width=True):
        st.session_state.results.append({
            "round": st.session_state.round_num,
            "theme": theme_key,
            "showed": list(st.session_state.items_to_remember),
            "selected": list(selected_now),
        })

        if st.session_state.round_num >= TOTAL_ROUNDS:
            st.session_state.phase = "summary"
        else:
            correct_count = len(set(selected_now) & set(st.session_state.items_to_remember))
            ratio = correct_count / len(st.session_state.items_to_remember) if st.session_state.items_to_remember else 0
            if ratio >= 0.8:
                st.session_state.items_count = min(MAX_ITEMS, st.session_state.items_count + 1)
            elif ratio <= 0.4:
                st.session_state.items_count = max(MIN_ITEMS, st.session_state.items_count - 1)

            st.session_state.round_num += 1
            st.session_state.items_to_remember = []
            st.session_state.phase = "encoding"
            st.session_state.display_time = ENCODING_SECONDS
        st.rerun()

# ---------------- SUMMARY ----------------
elif st.session_state.phase == "summary":
    total_secs = elapsed_seconds()
    st.balloons()
    st.markdown("<h2>🎉 完成啦！多謝你玩呢個遊戲</h2>", unsafe_allow_html=True)
    st.markdown(
        f"<p style='font-size:32px; font-weight:700; color:#111;'>"
        f"今次用咗 <b>{total_secs // 60} 分 {total_secs % 60} 秒</b>，"
        f"共玩咗 <b>{TOTAL_ROUNDS} 關</b>。</p>",
        unsafe_allow_html=True,
    )

    st.markdown("<p style='font-size:32px; font-weight:800; color:#111;'>每關 recap：</p>", unsafe_allow_html=True)
    for r in st.session_state.results:
        st.markdown(
            f"<div style='font-size:26px; font-weight:700; color:#111; "
            f"background:#F5F5F5; padding:14px; border-radius:10px; "
            f"border:3px solid #555; margin-bottom:10px;'>"
            f"<b>第 {r['round']} 關（{r['theme']}）</b><br>"
            f"關卡內容：{'、'.join(r['showed'])}<br>"
            f"長者揀咗：{'、'.join(r['selected']) if r['selected'] else '（無揀）'}"
            f"</div>",
            unsafe_allow_html=True,
        )

    st.info("呢版畀照顧者睇嘅，睇完可以繼續。")

    if st.button("再玩一次", type="primary", use_container_width=True):
        for k in list(st.session_state.keys()):
            del st.session_state[k]
        st.rerun()
