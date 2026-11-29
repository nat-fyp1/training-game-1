import streamlit as st
import random
import time
from datetime import datetime
import streamlit.components.v1 as components

# =========================================================
# CONFIG
# =========================================================
TOTAL_ROUNDS = 5
MIN_ITEMS = 3
MAX_ITEMS = 5
TTS_LANG = "zh-HK"

# =========================================================
# PAGE CONFIG
# =========================================================
st.set_page_config(
    page_title="香港街坊記憶王",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# CSS DESIGN
# =========================================================
st.markdown("""
<style>

/* ---------- Global ---------- */
html, body, [class*="css"] {
    font-size: 24px !important;
    color: #222222 !important;
}

h1 {
    font-size: 46px !important;
    font-weight: 800 !important;
    color: #1D3557 !important;
}

h2 {
    font-size: 34px !important;
    font-weight: 800 !important;
    color: #1D3557 !important;
}

p, label, .stMarkdown, .stText {
    font-size: 24px !important;
    color: #222222 !important;
    line-height: 1.55 !important;
}

/* ---------- Buttons ---------- */
.stButton > button {
    font-size: 25px !important;
    font-weight: 750 !important;
    padding: 15px 20px !important;
    border-radius: 16px !important;
    min-height: 65px !important;
    width: 100% !important;
    border: 3px solid #CBD5E1 !important;
    background-color: #FFFFFF !important;
    color: #1F2937 !important;
    transition: all 0.2s ease-in-out !important;
}

.stButton > button:hover {
    background-color: #EAF3FF !important;
    border-color: #4A90E2 !important;
    transform: translateY(-1px);
}

.stButton > button[kind="primary"] {
    background-color: #2F69AC !important;
    color: #FFFFFF !important;
    border: 3px solid #2F69AC !important;
}

.stButton > button[kind="primary"]:hover {
    background-color: #3D7FC5 !important;
    border-color: #3D7FC5 !important;
}

/* ---------- Sidebar ---------- */
section[data-testid="stSidebar"] * {
    font-size: 21px !important;
    color: #222222 !important;
    font-weight: 650 !important;
}

/* ---------- Phase header ---------- */
.phase-header {
    text-align: center;
    font-size: 31px;
    font-weight: 800;
    padding: 20px;
    border-radius: 20px;
    margin-bottom: 20px;
    background: #EAF2FC;
    color: #28558A;
    border: 3px solid #B7D2F0;
    animation: softFade 0.4s ease;
}

/* ---------- Soft transition ---------- */
@keyframes softFade {
    from {
        opacity: 0;
        transform: translateY(8px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

/* ---------- Item cards ---------- */
.item-box {
    text-align: center;
    background: #FFFFFF;
    border: 3px solid #8DB7E5;
    border-radius: 22px;
    padding: 24px 10px;
    margin-top: 12px;
    min-height: 210px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    animation: softFade 0.4s ease;
}

.item-zh {
    font-size: 36px;
    font-weight: 800;
    color: #111111;
}

.item-en {
    font-size: 20px;
    font-weight: 500;
    color: #666666;
    margin-top: 6px;
}

/* ---------- Question card ---------- */
.question-card {
    background: #F4F8FF;
    border: 3px solid #C5D9F3;
    border-radius: 20px;
    padding: 25px;
    margin: 15px 0;
    animation: softFade 0.4s ease;
}

.question-zh {
    font-size: 34px;
    font-weight: 800;
    color: #1D3557;
    text-align: center;
}

.question-en {
    font-size: 20px;
    font-weight: 500;
    color: #64748B;
    text-align: center;
    margin-top: 8px;
}

/* ---------- Gentle reminder ---------- */
.gentle-box {
    background: #F8F5FF;
    border: 2px solid #D9C9F3;
    border-radius: 16px;
    padding: 18px;
    margin: 15px 0;
    text-align: center;
    font-size: 23px;
    font-weight: 650;
    color: #57427E;
}

/* ---------- Recall ---------- */
.try-again-box {
    background: #FFF8E8;
    border: 3px solid #F1CB78;
    border-radius: 16px;
    padding: 20px;
    font-size: 25px;
    font-weight: 750;
    color: #8A5A12;
    margin: 16px 0;
    text-align: center;
}

.score-card {
    background: #EEF5FF;
    border: 3px solid #9FC5ED;
    border-radius: 20px;
    padding: 24px;
    margin: 18px 0;
}

/* ---------- Summary round cards ---------- */
.round-card {
    background: #F7F8FA;
    border: 2px solid #D3D9E0;
    border-radius: 16px;
    padding: 18px;
    margin-bottom: 14px;
    font-size: 22px;
    animation: softFade 0.35s ease;
}

/* ---------- Radio options ---------- */
div[data-testid="stRadio"] label {
    background: #FFFFFF;
    border: 2px solid #D9E2EC;
    border-radius: 14px;
    padding: 12px 15px;
    margin-bottom: 8px;
}

/* ---------- Progress ---------- */
div[data-testid="stProgressBar"] {
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# HONG KONG THEMES
# =========================================================
HK_THEMES = {

    "食物 Food": {
        "recall_prompt_zh": "頭先你見到啲咩食物？",
        "recall_prompt_en": "What food did you see just now?",
        "banner_emoji": "🍞",
        "items": [
            {"zh": "菠蘿油", "en": "Pineapple Bun", "emoji": "🍍"},
            {"zh": "蛋撻", "en": "Egg Tart", "emoji": "🥧"},
            {"zh": "絲襪奶茶", "en": "Milk Tea", "emoji": "🧋"},
            {"zh": "西多士", "en": "French Toast", "emoji": "🍞"},
            {"zh": "燒賣", "en": "Siu Mai", "emoji": "🥟"},
            {"zh": "魚蛋", "en": "Fish Ball", "emoji": "🍡"},
            {"zh": "雞蛋仔", "en": "Egg Waffle", "emoji": "🧇"},
        ],
    },

    "物件 Objects": {
        "recall_prompt_zh": "頭先你見到啲咩物件？",
        "recall_prompt_en": "What objects did you see just now?",
        "banner_emoji": "🛍️",
        "items": [
            {"zh": "紅白藍袋", "en": "Red White Blue Bag", "emoji": "🛍️"},
            {"zh": "電車", "en": "Tram", "emoji": "🚋"},
            {"zh": "雪糕車", "en": "Ice Cream Truck", "emoji": "🍦"},
            {"zh": "麻雀", "en": "Mahjong", "emoji": "🀄"},
            {"zh": "月餅盒", "en": "Mooncake Box", "emoji": "🎁"},
            {"zh": "風車", "en": "Pinwheel", "emoji": "🌬️"},
        ],
    },

    "地方 Places": {
        "recall_prompt_zh": "頭先我哋見到啲咩地方？",
        "recall_prompt_en": "What places did you see just now?",
        "banner_emoji": "🏙️",
        "items": [
            {"zh": "茶餐廳", "en": "Cha Chaan Teng", "emoji": "🍽️"},
            {"zh": "冰室", "en": "Bing Sutt", "emoji": "🧊"},
            {"zh": "士多", "en": "Local Store", "emoji": "🏪"},
            {"zh": "天星小輪", "en": "Star Ferry", "emoji": "⛴️"},
            {"zh": "大排檔", "en": "Dai Pai Dong", "emoji": "🍜"},
            {"zh": "街市", "en": "Wet Market", "emoji": "🥬"},
        ],
    },
}


# =========================================================
# INTERFERENCE QUESTIONS
# =========================================================
INTERFERENCE_QUESTIONS = [

    {
        "q_zh": "天空通常係咩顏色？",
        "q_en": "What colour is the sky?",
        "options": [
            {"zh": "藍色", "en": "Blue", "emoji": "🔵"},
            {"zh": "紅色", "en": "Red", "emoji": "🔴"},
            {"zh": "綠色", "en": "Green", "emoji": "🟢"},
        ],
        "answer": "藍色"
    },

    {
        "q_zh": "一日有幾多個鐘？",
        "q_en": "How many hours are there in a day?",
        "options": [
            {"zh": "12個", "en": "12 hours", "emoji": "🕛"},
            {"zh": "24個", "en": "24 hours", "emoji": "🕐"},
            {"zh": "48個", "en": "48 hours", "emoji": "🕑"},
        ],
        "answer": "24個"
    },

    {
        "q_zh": "香港的士通常係咩顏色？",
        "q_en": "What colour are HK taxis usually?",
        "options": [
            {"zh": "紅色", "en": "Red", "emoji": "🔴"},
            {"zh": "黃色", "en": "Yellow", "emoji": "🟡"},
            {"zh": "藍色", "en": "Blue", "emoji": "🔵"},
        ],
        "answer": "紅色"
    },

    {
        "q_zh": "以下邊樣係生果？",
        "q_en": "Which one is a fruit?",
        "options": [
            {"zh": "蘋果", "en": "Apple", "emoji": "🍎"},
            {"zh": "菜心", "en": "Choy Sum", "emoji": "🥬"},
            {"zh": "豬肉", "en": "Pork", "emoji": "🥩"},
        ],
        "answer": "蘋果"
    },

    {
        "q_zh": "農曆新年通常會食咩？",
        "q_en": "What do we eat during Lunar New Year?",
        "options": [
            {"zh": "月餅", "en": "Mooncake", "emoji": "🥮"},
            {"zh": "年糕", "en": "Rice Cake", "emoji": "🍡"},
            {"zh": "糭", "en": "Rice Dumpling", "emoji": "🍙"},
        ],
        "answer": "年糕"
    },

    {
        "q_zh": "香港邊樣交通工具可以喺海上行？",
        "q_en": "Which transport travels on the sea in Hong Kong?",
        "options": [
            {"zh": "巴士", "en": "Bus", "emoji": "🚌"},
            {"zh": "地鐵", "en": "MTR", "emoji": "🚇"},
            {"zh": "渡海小輪", "en": "Ferry", "emoji": "⛴️"},
        ],
        "answer": "渡海小輪"
    },
]


# =========================================================
# VOICE
# =========================================================
def speak(text: str):
    safe = (
        text.replace("\\", "\\\\")
            .replace("'", "\\'")
            .replace("\n", " ")
    )

    js = f"""
    <script>
    (function() {{
        if ('speechSynthesis' in window) {{
            window.speechSynthesis.cancel();

            const msg = new SpeechSynthesisUtterance('{safe}');
            msg.lang = '{TTS_LANG}';
            msg.rate = 0.85;
            msg.pitch = 1.0;

            window.speechSynthesis.speak(msg);
        }}
    }})();
    </script>
    """

    components.html(js, height=0)


# =========================================================
# GAME INITIALIZATION
# =========================================================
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

        "recall_options": [],
        "current_selected": set(),
        "locked_correct": set(),

        "narration_done_round": None,
        "narration_done_int": None,
        "narration_done_recall": None,

        "try_again_message": False,
        "first_attempt": None,
        "interference_answer": None,
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


# =========================================================
# HELPERS
# =========================================================
def pick_theme():

    keys = list(HK_THEMES.keys())

    if st.session_state.seen_themes:
        last_theme = st.session_state.seen_themes[-1]
        choices = [k for k in keys if k != last_theme]
    else:
        choices = keys

    if not choices:
        choices = keys

    return random.choice(choices)


def generate_items(theme_key, count):

    pool = HK_THEMES[theme_key]["items"]

    return random.sample(
        pool,
        min(count, len(pool))
    )


def pick_interference():

    return random.choice(INTERFERENCE_QUESTIONS)


def elapsed_seconds():

    if st.session_state.start_time is None:
        return 0

    return int(
        (datetime.now() - st.session_state.start_time).total_seconds()
    )


def start_round():

    theme_key = pick_theme()

    st.session_state.current_theme_key = theme_key
    st.session_state.seen_themes.append(theme_key)

    st.session_state.items_to_remember = generate_items(
        theme_key,
        st.session_state.items_count
    )

    st.session_state.interference = pick_interference()

    st.session_state.recall_options = []
    st.session_state.current_selected = set()
    st.session_state.locked_correct = set()

    st.session_state.first_attempt = None
    st.session_state.interference_answer = None

    st.session_state.narration_done_round = None
    st.session_state.narration_done_int = None
    st.session_state.narration_done_recall = None

    st.session_state.try_again_message = False

    st.session_state.phase = "encoding"


def build_recall_options(theme_key, correct_zh_names):

    pool = HK_THEMES[theme_key]["items"]

    distractor_pool = [
        item for item in pool
        if item["zh"] not in correct_zh_names
    ]

    distractors = random.sample(
        distractor_pool,
        min(2, len(distractor_pool))
    )

    correct_items = [
        item for item in pool
        if item["zh"] in correct_zh_names
    ]

    options = correct_items + distractors

    random.shuffle(options)

    return options


def calculate_round_accuracy(showed, selected):

    showed_set = set(showed)
    selected_set = set(selected)

    hits = showed_set & selected_set

    return len(hits) / len(showed_set) if showed_set else 0


def calc_accuracy(results):

    if not results:
        return 0.0

    total_correct = 0
    total_possible = 0

    for result in results:

        showed = set(result["showed"])
        first_selected = set(result["first_selected"])

        total_correct += len(showed & first_selected)
        total_possible += len(showed)

    return (
        total_correct / total_possible * 100
        if total_possible else 0.0
    )


def reset_game():

    for key in list(st.session_state.keys()):
        del st.session_state[key]

    st.rerun()


# =========================================================
# APP START
# =========================================================
init_game()


# =========================================================
# HEADER
# =========================================================
st.markdown(
    "<h1>🧠 香港街坊記憶王</h1>",
    unsafe_allow_html=True
)

st.markdown(
    "<p style='font-size:22px; color:#64748B;'>"
    "Hong Kong Neighbourhood Memory Game"
    "</p>",
    unsafe_allow_html=True
)


# =========================================================
# SIDEBAR
# =========================================================
with st.sidebar:

    st.markdown("### 📋 遊戲進度 Progress")

    st.markdown(
        f"**第幾關 Round**  \n"
        f"{st.session_state.round_num} / {TOTAL_ROUNDS}"
    )

    seconds = elapsed_seconds()

    st.markdown(
        f"**遊戲時間 Game Time**  \n"
        f"{seconds // 60} 分 {seconds % 60} 秒"
    )

    st.progress(
        min(
            st.session_state.round_num / TOTAL_ROUNDS,
            1.0
        )
    )

    st.markdown(
        f"**今關記憶項目 Items**  \n"
        f"{st.session_state.items_count} 樣"
    )

    st.divider()

    if st.button(
        "🔄 重新開始 Restart",
        key="sidebar_restart",
        use_container_width=True
    ):
        reset_game()


# =========================================================
# WELCOME
# =========================================================
if st.session_state.phase == "welcome":

    st.markdown(
        "<h2>👋 你好！歡迎嚟玩記憶小遊戲</h2>",
        unsafe_allow_html=True
    )

    st.markdown("""
    <div class="question-card">
        <div style="font-size:28px; font-weight:800;">
            玩法好簡單：
        </div>

        <div style="font-size:25px; line-height:1.8; margin-top:12px;">
            1. 睇幾樣嘢，慢慢記住佢哋。<br>
            2. 答一條輕鬆嘅問題。<br>
            3. 最後試下回想返頭先見過嘅嘢。<br><br>

            <b>總共 5 關。</b><br>
            慢慢玩，唔使緊張 😊
        </div>

        <div style="font-size:19px; color:#64748B; margin-top:20px;">
            Look at a few items, answer a simple question,
            and recall the items you saw.<br>
            5 rounds · Take your time.
        </div>
    </div>
    """, unsafe_allow_html=True)

    if st.button(
        "🚀 開始遊戲 Start",
        type="primary",
        key="btn_start",
        use_container_width=True
    ):

        st.session_state.start_time = datetime.now()

        start_round()

        st.rerun()


# =========================================================
# ENCODING - MEMORIZE ITEMS
# =========================================================
elif st.session_state.phase == "encoding":

    if not st.session_state.items_to_remember:
        start_round()

    theme_key = st.session_state.current_theme_key
    theme = HK_THEMES[theme_key]
    items = st.session_state.items_to_remember

    st.markdown(
        f"""
        <div class="phase-header">
            {theme['banner_emoji']}
            第 {st.session_state.round_num} 關：記憶時間<br>
            <span style="font-size:21px;">
                Round {st.session_state.round_num}: Remember
            </span>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class="gentle-box">
            請慢慢睇，記住以下幾樣嘢 😊<br>
            <span style="font-size:19px; color:#777;">
                Take your time and remember these items.
            </span>
        </div>
        """,
        unsafe_allow_html=True
    )

    names_text = "、".join(
        item["zh"] for item in items
    )

    if (
        st.session_state.narration_done_round
        != st.session_state.round_num
    ):

        speak("請慢慢記住：" + names_text)

        st.session_state.narration_done_round = (
            st.session_state.round_num
        )

    if st.button(
        "🔊 再聽一次 Listen Again",
        key=f"replay_enc_{st.session_state.round_num}"
    ):

        speak("請慢慢記住：" + names_text)

    # Memory cards
    cols = st.columns(len(items))

    for i, item in enumerate(items):

        with cols[i]:

            st.markdown(
                f"""
                <div class="item-box">
                    <div style="font-size:64px; margin-bottom:12px;">
                        {item['emoji']}
                    </div>

                    <div class="item-zh">
                        {item['zh']}
                    </div>

                    <div class="item-en">
                        {item['en']}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.markdown(
        """
        <div class="gentle-box">
            睇好之後，撳下一步就可以繼續啦。<br>
            <span style="font-size:19px;">
                Press Next whenever you are ready.
            </span>
        </div>
        """,
        unsafe_allow_html=True
    )

    if st.button(
        "好啦，下一步 →",
        type="primary",
        key=f"next_encoding_{st.session_state.round_num}",
        use_container_width=True
    ):

        st.session_state.phase = "interference"

        st.rerun()


# =========================================================
# INTERFERENCE - A RELAXED QUESTION
# =========================================================
elif st.session_state.phase == "interference":

    q = st.session_state.interference

    st.markdown(
        """
        <div class="phase-header">
            ☕ 輕鬆一下<br>
            <span style="font-size:21px;">
                A Little Break
            </span>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class="gentle-box">
            好叻！我哋休息一下，答條簡單問題先 😊<br>
            <span style="font-size:19px;">
                Let's take a little break and answer a simple question.
            </span>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        f"""
        <div class="question-card">
            <div class="question-zh">
                {q['q_zh']}
            </div>

            <div class="question-en">
                {q['q_en']}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    if (
        st.session_state.narration_done_int
        != st.session_state.round_num
    ):

        speak(q["q_zh"])

        st.session_state.narration_done_int = (
            st.session_state.round_num
        )

    if st.button(
        "🔊 再聽一次 Listen Again",
        key=f"replay_int_{st.session_state.round_num}"
    ):

        speak(q["q_zh"])

    option_labels = [
        f"{opt['emoji']}　{opt['zh']}　/　{opt['en']}"
        for opt in q["options"]
    ]

    selected_interference = st.radio(
        "請選擇一個答案： Choose an answer:",
        option_labels,
        index=None,
        key=f"int_radio_{st.session_state.round_num}"
    )

    st.markdown(
        """
        <div class="gentle-box">
            答完就可以繼續啦！<br>
            <span style="font-size:19px;">
                When you're ready, let's continue.
            </span>
        </div>
        """,
        unsafe_allow_html=True
    )

    if st.button(
        "好啦！繼續 →",
        type="primary",
        key=f"next_interference_{st.session_state.round_num}",
        use_container_width=True,
        disabled=(selected_interference is None)
    ):

        st.session_state.interference_answer = selected_interference

        st.session_state.phase = "recall"

        st.session_state.current_selected = set()
        st.session_state.locked_correct = set()
        st.session_state.try_again_message = False
        st.session_state.first_attempt = None

        st.rerun()


# =========================================================
# RECALL
# =========================================================
elif st.session_state.phase == "recall":

    theme_key = st.session_state.current_theme_key
    theme = HK_THEMES[theme_key]

    correct_zh = [
        item["zh"]
        for item in st.session_state.items_to_remember
    ]

    st.markdown(
        """
        <div class="phase-header">
            🤔 一齊回想<br>
            <span style="font-size:21px;">
                Let's Remember Together
            </span>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        f"""
        <div class="question-card">
            <div class="question-zh">
                {theme['recall_prompt_zh']}
            </div>

            <div class="question-en">
                {theme['recall_prompt_en']}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    if (
        st.session_state.narration_done_recall
        != st.session_state.round_num
    ):

        speak(theme["recall_prompt_zh"])

        st.session_state.narration_done_recall = (
            st.session_state.round_num
        )

    if st.button(
        "🔊 再聽一次 Listen Again",
        key=f"replay_recall_{st.session_state.round_num}"
    ):

        speak(theme["recall_prompt_zh"])

    if st.session_state.try_again_message:

        st.markdown(
            """
            <div class="try-again-box">
                冇問題，我哋再試一次 😊<br>
                <span style="font-size:19px; font-weight:500;">
                    Some answers are missing.
                    Let's try again together!
                </span>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown(
        """
        <div class="gentle-box">
            揀返頭先見過嘅物件。可以揀多過一個。<br>
            <span style="font-size:19px;">
                Select the items you saw. You can choose more than one.
            </span>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Create options once per round
    if not st.session_state.recall_options:

        st.session_state.recall_options = build_recall_options(
            theme_key,
            correct_zh
        )

    options = st.session_state.recall_options

    cols = st.columns(2)

    for idx, opt in enumerate(options):

        with cols[idx % 2]:

            zh = opt["zh"]

            is_locked = (
                zh in st.session_state.locked_correct
            )

            is_selected = (
                zh in st.session_state.current_selected
            )

            # Correct answers already selected are locked
            if is_locked:

                st.button(
                    f"✅　{opt['emoji']}　{opt['zh']}",
                    key=f"locked_{st.session_state.round_num}_{zh}",
                    type="primary",
                    use_container_width=True,
                    disabled=True
                )

            else:

                label = (
                    f"✅　{opt['emoji']}　{opt['zh']}"
                    if is_selected
                    else f"{opt['emoji']}　{opt['zh']}"
                )

                btn_type = (
                    "primary" if is_selected else "secondary"
                )

                if st.button(
                    label,
                    key=f"toggle_{st.session_state.round_num}_{zh}",
                    type=btn_type,
                    use_container_width=True
                ):

                    if is_selected:

                        st.session_state.current_selected.discard(zh)

                    else:

                        st.session_state.current_selected.add(zh)

                    st.rerun()

    st.write("")

    # -----------------------------------------------------
    # FINISH ROUND
    # -----------------------------------------------------
    if st.button(
        "完成今關 Finish Round ✓",
        type="primary",
        key=f"finish_round_{st.session_state.round_num}",
        use_container_width=True
    ):

        selected = set(
            st.session_state.current_selected
        )

        correct_set = set(correct_zh)

        hits = correct_set & selected

        first_attempt = st.session_state.first_attempt

        # Save the very first attempt only once
        if first_attempt is None:

            first_attempt = list(selected)

            st.session_state.first_attempt = first_attempt

        first_attempt_set = set(first_attempt)

        ratio = (
            len(correct_set & first_attempt_set)
            / len(correct_set)
            if correct_set else 0
        )

        # Current attempt result
        current_ratio = (
            len(hits) / len(correct_set)
            if correct_set else 0
        )

        # -------------------------------------------------
        # Allow completion at 80% or above on current attempt
        # -------------------------------------------------
        if current_ratio >= 0.8:

            st.session_state.results.append({
                "round": st.session_state.round_num,
                "theme": theme_key,
                "showed": correct_zh,
                "first_selected": list(first_attempt),
                "final_selected": list(selected),
                "first_accuracy": ratio,
                "final_accuracy": current_ratio,
            })

            # Adjust difficulty based on FIRST attempt
            if ratio >= 0.8:

                st.session_state.items_count = min(
                    MAX_ITEMS,
                    st.session_state.items_count + 1
                )

            elif ratio <= 0.4:

                st.session_state.items_count = max(
                    MIN_ITEMS,
                    st.session_state.items_count - 1
                )

            # End game or start next round
            if st.session_state.round_num >= TOTAL_ROUNDS:

                st.session_state.phase = "summary"

            else:

                st.session_state.round_num += 1

                st.session_state.items_to_remember = []
                st.session_state.recall_options = []
                st.session_state.current_selected = set()
                st.session_state.locked_correct = set()
                st.session_state.try_again_message = False

                start_round()

            st.rerun()

        # -------------------------------------------------
        # Retry: lock correct answers, let user fix others
        # -------------------------------------------------
        else:

            st.session_state.current_selected = hits
            st.session_state.locked_correct = hits

            st.session_state.try_again_message = True

            st.rerun()


# =========================================================
# SUMMARY
# =========================================================
elif st.session_state.phase == "summary":

    total_secs = elapsed_seconds()

    accuracy = calc_accuracy(
        st.session_state.results
    )

    st.balloons()

    st.markdown(
        "<h2>🎉 完成啦！多謝你玩呢個遊戲</h2>",
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class="gentle-box">
            做得好好！完成晒全部遊戲啦 😊<br>
            <span style="font-size:19px;">
                Well done! You completed all the rounds.
            </span>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        f"""
        <div class="score-card">

            <div style="font-size:29px; font-weight:800;">
                📊 遊戲總結 Score Summary
            </div>

            <div style="font-size:25px; margin-top:15px; line-height:1.8;">

                初次回憶準確率 First-attempt accuracy：
                <b>{accuracy:.0f}%</b><br>

                遊戲時間 Total time：
                <b>{total_secs // 60} 分 {total_secs % 60} 秒</b><br>

                完成關數 Rounds completed：
                <b>{len(st.session_state.results)} / {TOTAL_ROUNDS}</b>

            </div>

        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("### 📋 每關詳情 Round Details")

    for result in st.session_state.results:

        showed_set = set(result["showed"])

        first_set = set(result["first_selected"])
        final_set = set(result["final_selected"])

        hits_first = showed_set & first_set
        misses_first = showed_set - first_set
        extra_first = first_set - showed_set

        first_ratio = (
            len(hits_first) / len(showed_set)
            if showed_set else 0
        )

        status = (
            "🟢" if first_ratio >= 0.8
            else "🟡" if first_ratio >= 0.5
            else "🔵"
        )

        st.markdown(
            f"""
            <div class="round-card">

                <b>{status} 第 {result['round']} 關</b>
                （{result['theme']}）<br><br>

                <b>初次準確率 First attempt:</b>
                {first_ratio * 100:.0f}%<br>

                <b>正確 Correct:</b>
                {'、'.join(hits_first) if hits_first else '無'}<br>

                <b>漏選 Missed:</b>
                {'、'.join(misses_first) if misses_first else '無'}<br>

                <b>多選 Extra selections:</b>
                {'、'.join(extra_first) if extra_first else '無'}<br>

                <b>最後完成 Final selections:</b>
                {'、'.join(final_set) if final_set else '無'}

            </div>
            """,
            unsafe_allow_html=True
        )

    st.info(
        "呢個遊戲主要用作認知刺激活動。"
        "This activity is intended for cognitive stimulation."
    )

    if st.button(
        "🔄 再玩一次 Play Again",
        type="primary",
        key="play_again_btn",
        use_container_width=True
    ):

        reset_game()
