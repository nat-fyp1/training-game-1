import streamlit as st
import random
import time
from datetime import datetime

# ---------------- CONFIG ----------------
TOTAL_ROUNDS = 5
ENCODING_SECONDS = 12
MIN_ITEMS = 3
MAX_ITEMS = 5

# ---------------- GLOBAL STYLES (bigger + higher contrast) ----------------
st.set_page_config(page_title="香港街坊記憶王", page_icon="🧠", layout="wide")

st.markdown("""
<style>
    html, body, [class*="css"] {
        font-size: 24px !important;
        color: #111111 !important;
    }
    h1 { font-size: 48px !important; font-weight: 800 !important; color: #111 !important; }
    h2 { font-size: 40px !important; font-weight: 800 !important; color: #111 !important; }
    h3 { font-size: 34px !important; font-weight: 800 !important; color: #111 !important; }
    p, label, .stMarkdown, .stText {
        font-size: 26px !important;
        color: #111111 !important;
        font-weight: 600 !important;
    }
    /* Radio buttons bigger */
    div[role="radiogroup"] label {
        font-size: 28px !important;
        font-weight: 700 !important;
        padding: 14px 20px !important;
        border: 3px solid #333 !important;
        border-radius: 12px !important;
        margin-bottom: 12px !important;
        background: #FFFFFF !important;
        color: #111 !important;
    }
    /* Buttons bigger and high contrast */
    .stButton > button {
        font-size: 26px !important;
        font-weight: 800 !important;
        padding: 16px 24px !important;
        border-radius: 14px !important;
        background-color: #0D47A1 !important;
        color: #FFFFFF !important;
        border: 3px solid #0D47A1 !important;
    }
    .stButton > button:hover {
        background-color: #1565C0 !important;
        color: #FFFFFF !important;
    }
    /* Sidebar */
    section[data-testid="stSidebar"] * {
        font-size: 22px !important;
        color: #111 !important;
        font-weight: 700 !important;
    }
    /* Images centred */
    img { display: block; margin-left: auto; margin-right: auto; }
</style>
""", unsafe_allow_html=True)

# ---------------- THEMED CONTENT WITH IMAGES ----------------
HK_THEMES = {
    "食物": {
        "recall_prompt": "頭先你食咗啲咩？",
        "banner_emoji": "🍞",
        "items": [
            {"name": "菠蘿油",   "img": "https://placehold.co/320x320/FFF3E0/000?text=菠蘿油"},
            {"name": "蛋撻",     "img": "https://placehold.co/320x320/FFF3E0/000?text=蛋撻"},
            {"name": "絲襪奶茶", "img": "https://placehold.co/320x320/FFF3E0/000?text=絲襪奶茶"},
            {"name": "西多士",   "img": "https://placehold.co/320x320/FFF3E0/000?text=西多士"},
            {"name": "燒賣",     "img": "https://placehold.co/320x320/FFF3E0/000?text=燒賣"},
            {"name": "魚蛋",     "img": "https://placehold.co/320x320/FFF3E0/000?text=魚蛋"},
            {"name": "雞蛋仔",   "img": "https://placehold.co/320x320/FFF3E0/000?text=雞蛋仔"},
        ],
    },
    "物件": {
        "recall_prompt": "頭先你見到啲咩物件？",
        "banner_emoji": "🛍️",
        "items": [
            {"name": "紅白藍袋", "img": "https://placehold.co/320x320/E3F2FD/000?text=紅白藍袋"},
            {"name": "電車",     "img": "https://placehold.co/320x320/E3F2FD/000?text=電車"},
            {"name": "雪糕車",   "img": "https://placehold.co/320x320/E3F2FD/000?text=雪糕車"},
            {"name": "麻雀",     "img": "https://placehold.co/320x320/E3F2FD/000?text=麻雀"},
            {"name": "月餅盒",   "img": "https://placehold.co/320x320/E3F2FD/000?text=月餅盒"},
            {"name": "風車",     "img": "https://placehold.co/320x320/E3F2FD/000?text=風車"},
        ],
    },
    "地方": {
        "recall_prompt": "頭先我哋去咗邊度？",
        "banner_emoji": "🏙️",
        "items": [
            {"name": "茶餐廳",   "img": "https://placehold.co/320x320/E8F5E9/000?text=茶餐廳"},
            {"name": "冰室",     "img": "https://placehold.co/320x320/E8F5E9/000?text=冰室"},
            {"name": "士多",     "img": "https://placehold.co/320x320/E8F5E9/000?text=士多"},
            {"name": "天星小輪", "img": "https://placehold.co/320x320/E8F5E9/000?text=天星小輪"},
            {"name": "大排檔",   "img": "https://placehold.co/320x320/E8F5E9/000?text=大排檔"},
            {"name": "街市",     "img": "https://placehold.co/320x320/E8F5E9/000?text=街市"},
        ],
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
        "message": "",
        "seen_themes": [],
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

def adjust_difficulty(correct, total):
    ratio = correct / total if total else 0
    if ratio >= 0.8:
        st.session_state.items_count = min(MAX_ITEMS, st.session_state.items_count + 1)
        st.session_state.message = "好叻呀！下一關會多少少嘢記～"
    elif ratio <= 0.4:
        st.session_state.items_count = max(MIN_ITEMS, st.session_state.items_count - 1)
        st.session_state.message = "唔緊要，我哋慢慢嚟，玩返輕鬆啲先。"
    else:
        st.session_state.message = "做得好，繼續保持！"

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
    <p style='font-size:28px; line-height:1.8;'>
    <b>玩法好簡單：</b><br>
    1. 會俾你睇幾張相，請記住佢哋。<br>
    2. 然後答一條簡單問題（放鬆一下）。<br>
    3. 最後請你揀返頭先見到嘅嘢。<br><br>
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
        f"<div style='text-align:center; font-size:36px; font-weight:800; padding:18px; "
        f"background:#FFF8E1; color:#111; border:4px solid #F9A825; border-radius:14px; "
        f"margin-bottom:20px;'>"
        f"{theme['banner_emoji']} 第 {st.session_state.round_num} 關：{theme_key}篇</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<p style='font-size:32px; font-weight:800; color:#111;'>請記住以下呢幾樣嘢：</p>",
        unsafe_allow_html=True,
    )

    items = st.session_state.items_to_remember
    cols = st.columns(len(items))
    for i, item in enumerate(items):
        with cols[i]:
            st.image(item["img"], use_column_width=True)
            st.markdown(
                f"<div style='text-align:center; font-size:38px; font-weight:800; "
                f"color:#111; margin-top:10px;'>{item['name']}</div>",
                unsafe_allow_html=True,
            )

    # Countdown timer (big)
    placeholder = st.empty()
    for s in range(st.session_state.display_time, 0, -1):
        placeholder.markdown(
            f"<div style='text-align:center; font-size:34px; font-weight:800; "
            f"color:#B71C1C; padding:12px;'>⏱️ 仲有 {s} 秒…</div>",
            unsafe_allow_html=True,
        )
        time.sleep(1)
    placeholder.empty()
    st.session_state.phase = "interference"
    st.rerun()

# ---------------- INTERFERENCE ----------------
elif st.session_state.phase == "interference":
    st.markdown(
        "<p style='font-size:38px; font-weight:800; color:#111;'>"
        "☕ 中場休息：答條輕鬆問題</p>",
        unsafe_allow_html=True,
    )
    q = st.session_state.interference
    st.markdown(
        f"<p style='font-size:34px; font-weight:800; color:#111; "
        f"background:#E3F2FD; padding:20px; border-radius:12px; "
        f"border:3px solid #1565C0;'>{q['q']}</p>",
        unsafe_allow_html=True,
    )

    choice = st.radio(
        "請選擇：", q["options"], index=None,
        key=f"int_{st.session_state.round_num}",
    )

    if st.button("遞交答案", type="primary", use_container_width=True):
        with st.spinner("準備下一題…"):
            time.sleep(2)
        st.session_state.phase = "recall"
        st.rerun()

# ---------------- RECALL ----------------
elif st.session_state.phase == "recall":
    theme_key = st.session_state.current_theme_key
    theme = HK_THEMES[theme_key]
    prompt = theme["recall_prompt"]

    st.markdown(
        f"<p style='font-size:40px; font-weight:800; color:#111; "
        f"background:#FFF3E0; padding:20px; border-radius:12px; "
        f"border:3px solid #E65100;'>🤔 {prompt}</p>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<p style='font-size:30px; font-weight:800; color:#111;'>"
        "請揀返頭先見到嘅嘢：</p>",
        unsafe_allow_html=True,
    )

    # Build picture+word options pool
    correct_items = st.session_state.items_to_remember
    correct_names = [it["name"] for it in correct_items]
    same_theme_pool = [it for it in theme["items"] if it["name"] not in correct_names]
    distractors = random.sample(same_theme_pool, min(3, len(same_theme_pool)))
    options = correct_items + distractors
    random.shuffle(options)

    recall_key = f"recall_{st.session_state.round_num}"
    user_answers = []

    for i in range(st.session_state.items_count):
        st.markdown(
            f"<p style='font-size:32px; font-weight:800; color:#111; "
            f"margin-top:24px;'>第 {i+1} 樣：</p>",
            unsafe_allow_html=True,
        )
        cols = st.columns(len(options))
        selected = st.session_state.get(f"{recall_key}_pick_{i}", None)
        for j, opt in enumerate(options):
            with cols[j]:
                st.image(opt["img"], use_column_width=True)
                if st.button(
                    opt["name"],
                    key=f"{recall_key}_btn_{i}_{j}",
                    use_container_width=True,
                ):
                    st.session_state[f"{recall_key}_pick_{i}"] = opt["name"]
                    selected = opt["name"]
                if selected == opt["name"]:
                    st.markdown(
                        "<div style='text-align:center; font-size:26px; "
                        "color:#FFFFFF; background:#2E7D32; font-weight:800; "
                        "padding:8px; border-radius:8px;'>✓ 已揀</div>",
                        unsafe_allow_html=True,
                    )
        user_answers.append(selected)

    st.write("")
    if st.button("對答案", type="primary", use_container_width=True):
        remaining = correct_names.copy()
        correct = 0
        for a in user_answers:
            if a and a in remaining:
                correct += 1
                remaining.remove(a)

        total = st.session_state.items_count
        st.markdown(
            f"<p style='font-size:36px; font-weight:800; color:#1B5E20; "
            f"background:#E8F5E9; padding:20px; border-radius:12px; "
            f"border:3px solid #2E7D32;'>"
            f"你記啱咗 {correct} / {total} 樣嘢！</p>",
            unsafe_allow_html=True,
        )
        st.markdown(
            f"<p style='font-size:30px; font-weight:800; color:#111; "
            f"background:#FFF8E1; padding:20px; border-radius:12px; "
            f"border:3px solid #F9A825;'>"
            f"正確答案係：{'、'.join(correct_names)}</p>",
            unsafe_allow_html=True,
        )

        st.session_state.results.append({
            "round": st.session_state.round_num,
            "theme": theme_key,
            "items": total,
            "correct": correct,
        })

        adjust_difficulty(correct, total)

        if st.session_state.round_num >= TOTAL_ROUNDS:
            st.session_state.phase = "summary"
        else:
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
        f"<p style='font-size:30px; font-weight:700; color:#111;'>"
        f"今次用咗 <b>{total_secs // 60} 分 {total_secs % 60} 秒</b>，"
        f"共玩咗 <b>{TOTAL_ROUNDS} 關</b>。</p>",
        unsafe_allow_html=True,
    )

    total_correct = sum(r["correct"] for r in st.session_state.results)
    total_items = sum(r["items"] for r in st.session_state.results)
    pct = int(100 * total_correct / total_items) if total_items else 0
    st.markdown(
        f"<p style='font-size:44px; font-weight:800; color:#0D47A1; "
        f"background:#E3F2FD; padding:24px; border-radius:14px; "
        f"border:4px solid #0D47A1; text-align:center;'>"
        f"整體準確率：{pct}%</p>",
        unsafe_allow_html=True,
    )

    st.markdown("<p style='font-size:30px; font-weight:800; color:#111;'>每關表現：</p>", unsafe_allow_html=True)
    for r in st.session_state.results:
        st.markdown(
            f"<p style='font-size:28px; font-weight:700; color:#111;'>"
            f"第 {r['round']} 關（{r['theme']}）：{r['correct']} / {r['items']} 樣嘢</p>",
            unsafe_allow_html=True,
        )

    if pct >= 80:
        st.success("非常好！你今日嘅記性真係好掂 👍")
    elif pct >= 50:
        st.info("做得唔錯，繼續保持 💪")
    else:
        st.info("今日玩得開心就好，下次再玩會更輕鬆 😊")

    if st.button("再玩一次", type="primary", use_container_width=True):
        for k in list(st.session_state.keys()):
            del st.session_state[k]
        st.rerun()
