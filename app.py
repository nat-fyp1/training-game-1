import streamlit as st
import random
import time
from datetime import datetime

# ---------------- CONFIG ----------------
TOTAL_ROUNDS = 5
ENCODING_SECONDS = 6
INTERFERENCE_SECONDS = 25
MIN_ITEMS = 3
MAX_ITEMS = 5

# ---------------- THEMED CONTENT WITH IMAGES ----------------
# Replace the "img" URLs with your own Hong Kong photos later.
# Use direct image links (ending in .jpg / .png) for best results.
HK_THEMES = {
    "食物": {
        "recall_prompt": "頭先你食咗啲咩？",
        "banner_emoji": "🍞",
        "items": [
            {"name": "菠蘿油",   "img": "https://placehold.co/200x200/FFF3E0/333?text=菠蘿油"},
            {"name": "蛋撻",     "img": "https://placehold.co/200x200/FFF3E0/333?text=蛋撻"},
            {"name": "絲襪奶茶", "img": "https://placehold.co/200x200/FFF3E0/333?text=絲襪奶茶"},
            {"name": "西多士",   "img": "https://placehold.co/200x200/FFF3E0/333?text=西多士"},
            {"name": "燒賣",     "img": "https://placehold.co/200x200/FFF3E0/333?text=燒賣"},
            {"name": "魚蛋",     "img": "https://placehold.co/200x200/FFF3E0/333?text=魚蛋"},
            {"name": "雞蛋仔",   "img": "https://placehold.co/200x200/FFF3E0/333?text=雞蛋仔"},
        ],
    },
    "物件": {
        "recall_prompt": "頭先你見到啲咩物件？",
        "banner_emoji": "🛍️",
        "items": [
            {"name": "紅白藍袋", "img": "https://placehold.co/200x200/E3F2FD/333?text=紅白藍袋"},
            {"name": "電車",     "img": "https://placehold.co/200x200/E3F2FD/333?text=電車"},
            {"name": "雪糕車",   "img": "https://placehold.co/200x200/E3F2FD/333?text=雪糕車"},
            {"name": "麻雀",     "img": "https://placehold.co/200x200/E3F2FD/333?text=麻雀"},
            {"name": "月餅盒",   "img": "https://placehold.co/200x200/E3F2FD/333?text=月餅盒"},
            {"name": "風車",     "img": "https://placehold.co/200x200/E3F2FD/333?text=風車"},
        ],
    },
    "地方": {
        "recall_prompt": "頭先我哋去咗邊度？",
        "banner_emoji": "🏙️",
        "items": [
            {"name": "茶餐廳",   "img": "https://placehold.co/200x200/E8F5E9/333?text=茶餐廳"},
            {"name": "冰室",     "img": "https://placehold.co/200x200/E8F5E9/333?text=冰室"},
            {"name": "士多",     "img": "https://placehold.co/200x200/E8F5E9/333?text=士多"},
            {"name": "天星小輪", "img": "https://placehold.co/200x200/E8F5E9/333?text=天星小輪"},
            {"name": "大排檔",   "img": "https://placehold.co/200x200/E8F5E9/333?text=大排檔"},
            {"name": "街市",     "img": "https://placehold.co/200x200/E8F5E9/333?text=街市"},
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
st.set_page_config(page_title="香港街坊記憶王", page_icon="🧠", layout="centered")
init_game()

st.title("🧠 香港街坊記憶王")
st.caption("一個 10 分鐘嘅記憶小遊戲，幫你輕鬆訓練記性。")

# Sidebar progress
with st.sidebar:
    st.header("進度")
    st.metric("第幾關", f"{st.session_state.round_num} / {TOTAL_ROUNDS}")
    st.metric("已用時間", f"{elapsed_seconds() // 60} 分 {elapsed_seconds() % 60} 秒")
    st.progress(min(st.session_state.round_num / TOTAL_ROUNDS, 1.0))
    if st.button("重新開始"):
        for k in list(st.session_state.keys()):
            del st.session_state[k]
        st.rerun()

# ---------------- WELCOME ----------------
if st.session_state.phase == "welcome":
    st.subheader("👋 你好！歡迎嚟玩記憶小遊戲")
    st.write("""
    **玩法好簡單：**
    1. 會俾你睇幾張相，請記住佢哋。
    2. 然後答一條簡單問題（放鬆一下）。
    3. 最後請你講返頭先見到嘅嘢。

    總共玩 **5 關**，大約 **10 分鐘**。慢慢玩，唔使緊張 😊
    """)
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
        f"<div style='text-align:center; font-size:22px; padding:10px; "
        f"background:#FFF8E1; border-radius:10px; margin-bottom:12px;'>"
        f"{theme['banner_emoji']} 第 {st.session_state.round_num} 關：{theme_key}篇</div>",
        unsafe_allow_html=True,
    )
    st.write("請記住以下呢幾樣嘢：")

    items = st.session_state.items_to_remember
    cols = st.columns(len(items))
    for i, item in enumerate(items):
        with cols[i]:
            st.image(item["img"], use_column_width=True)
            st.markdown(
                f"<div style='text-align:center; font-size:20px; font-weight:bold;'>{item['name']}</div>",
                unsafe_allow_html=True,
            )

    placeholder = st.empty()
    for s in range(st.session_state.display_time, 0, -1):
        placeholder.info(f"⏱️ 仲有 {s} 秒…")
        time.sleep(1)
    placeholder.empty()
    st.session_state.phase = "interference"
    st.rerun()

# ---------------- INTERFERENCE ----------------
elif st.session_state.phase == "interference":
    st.subheader("☕ 中場休息：答條輕鬆問題")
    q = st.session_state.interference
    st.write(q["q"])

    choice = st.radio("請選擇：", q["options"], index=None, key=f"int_{st.session_state.round_num}")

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

    st.subheader(f"🤔 {prompt}")
    st.caption("可以自己打入去，或者喺右邊揀返都得。")

    correct_names = [it["name"] for it in st.session_state.items_to_remember]
    same_theme_pool = [it["name"] for it in theme["items"] if it["name"] not in correct_names]
    distractors = random.sample(same_theme_pool, min(3, len(same_theme_pool)))
    options_pool = correct_names + distractors
    random.shuffle(options_pool)

    recall_key = f"recall_inputs_{st.session_state.round_num}"
    user_answers = []

    for i in range(st.session_state.items_count):
        st.write(f"**第 {i+1} 樣：**")
        col1, col2 = st.columns([3, 2])
        with col1:
            typed = st.text_input(
                "自己打", key=f"{recall_key}_text_{i}",
                label_visibility="collapsed", placeholder="打入答案…"
            )
        with col2:
            picked = st.selectbox(
                "或者揀", ["(唔用揀選)"] + options_pool,
                key=f"{recall_key}_sel_{i}", label_visibility="collapsed"
            )
        ans = typed.strip() if typed.strip() else (picked if picked != "(唔用揀選)" else "")
        user_answers.append(ans)

    if st.button("對答案", type="primary", use_container_width=True):
        remaining = correct_names.copy()
        correct = 0
        for a in user_answers:
            if a in remaining:
                correct += 1
                remaining.remove(a)

        total = st.session_state.items_count
        st.success(f"你記啱咗 **{correct} / {total}** 樣嘢！")
        st.info(f"正確答案係：**{'、'.join(correct_names)}**")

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
    st.subheader("🎉 完成啦！多謝你玩呢個遊戲")
    st.write(f"今次用咗 **{total_secs // 60} 分 {total_secs % 60} 秒**，共玩咗 **{TOTAL_ROUNDS} 關**。")

    total_correct = sum(r["correct"] for r in st.session_state.results)
    total_items = sum(r["items"] for r in st.session_state.results)
    pct = int(100 * total_correct / total_items) if total_items else 0
    st.metric("整體準確率", f"{pct}%")

    st.write("**每關表現：**")
    for r in st.session_state.results:
        st.write(f"- 第 {r['round']} 關（{r['theme']}）：{r['correct']} / {r['items']} 樣嘢")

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
