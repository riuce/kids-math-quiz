import streamlit as st
import random
import streamlit.components.v1 as components

# ページ設定
st.set_page_config(page_title="たのしい！けいさんクイズ", layout="centered")

# カスタムCSSでデザインを調整
st.markdown("""
    <style>
    /* 全体の背景色（パステルカラー） */
    .stApp {
        background-color: #FFF9C4;
    }
    
    /* 大きな文字のスタイル */
    .big-font {
        font-size: 80px !important;
        font-weight: bold;
        text-align: center;
        color: #FF5722;
        margin-bottom: 20px;
    }
    
    .result-font {
        font-size: 40px !important;
        font-weight: bold;
        text-align: center;
        margin-top: 20px;
    }
    
    /* 入力欄のカスタマイズ */
    div[data-testid="stNumberInput"], div[data-testid="stNumberInput"] > div {
        height: 240px !important;
        min-height: 240px !important;
    }
    
    div[data-baseweb="input"] {
        font-size: 80px !important;
        height: 240px !important;
        background-color: white !important;
    }
    
    /* 入力欄の中のテキストも大きくする */
    input {
        font-size: 80px !important;
        text-align: center !important;
        height: 240px !important;
        padding: 0 !important;
        display: flex !important;
        align-items: center !important;
    }
    
    /* ボタンのスタイル */
    div.stButton > button {
        width: 100%;
        height: 80px;
        font-size: 30px !important;
        border-radius: 20px;
        border: 4px solid #FFC107;
        background-color: #4CAF50;
        color: white;
        font-weight: bold;
        transition: 0.3s;
    }
    
    div.stButton > button:hover {
        background-color: #45a049;
        transform: scale(1.05);
    }
    
    /* 次の問題ボタンの色を変える */
    div.stButton:nth-child(2) > button {
        background-color: #2196F3;
        border: 4px solid #03A9F4;
    }
    </style>
    """, unsafe_allow_html=True)

def generate_question():
    """新しい問題をランダムに生成する"""
    q_type = random.choice(["+", "-", "×"])
    
    if q_type == "+":
        a = random.randint(1, 9)
        b = random.randint(1, 9)
        ans = a + b
        symbol = "+"
    elif q_type == "-":
        # 答えが0以上になるように、1つ目の数字を大きくする
        b = random.randint(1, 9)
        a = random.randint(b, 18) # 引き算は少し幅を持たせるが、引く数は1桁
        ans = a - b
        symbol = "-"
    else: # ×
        a = random.randint(1, 9)
        b = random.randint(1, 9)
        ans = a * b
        symbol = "×"
    
    return a, symbol, b, ans

# セッション状態の初期化
if 'question' not in st.session_state:
    st.session_state.question = generate_question()
    st.session_state.answered = False
    st.session_state.result_msg = ""
    st.session_state.result_color = "black"
    st.session_state.last_checked_input = None

# タイトル
st.markdown("<h1 style='text-align: center; color: #E91E63;'>🔢 けいさんクイズ 🔢</h1>", unsafe_allow_html=True)

# 問題表示
a, symbol, b, ans = st.session_state.question
st.markdown(f'<div class="big-font">{a} {symbol} {b} = ？</div>', unsafe_allow_html=True)

# 入力欄
# keyを問題ごとに変えることで入力をリセットする
# value=None を指定することで、最初は空欄にする
input_key = f"input_{st.session_state.question}"

def check_ans_logic(val):
    if val is not None:
        if val == ans:
            # 正解の場合は自動で次の問題へ
            st.session_state.question = generate_question()
            st.session_state.answered = False
            st.session_state.result_msg = "せいかい！つぎの問題だよ ✨"
            st.session_state.result_color = "#4CAF50"
            st.session_state.last_checked_input = None
            st.rerun()
        else:
            # 不正解の場合はメッセージを表示
            st.session_state.result_msg = f"ざんねん！こたえは {ans} だよ"
            st.session_state.result_color = "#F44336"
            st.session_state.answered = True
            st.session_state.last_checked_input = val

user_input = st.number_input(
    "こたえを いれてね：", 
    min_value=0, 
    step=1, 
    value=None, 
    key=input_key, 
    label_visibility="collapsed"
)

# オートフォーカス用のJSを埋め込む（rerunのたびに実行されるよう、問題内容をスクリプトに含める）
components.html(
    f"""
    <script>
        // 問題ID: {st.session_state.question}
        function focusInput() {{
            var inputs = window.parent.document.querySelectorAll('input[data-testid="stNumberInputField"]');
            if (inputs && inputs.length > 0) {{
                // 最新の入力欄（通常は最後の一つ）にフォーカス
                var input = inputs[inputs.length - 1];
                input.focus();
                return true;
            }}
            return false;
        }}
        
        // DOMの準備ができるまで繰り返す
        var attempt = 0;
        var interval = setInterval(function() {{
            if (focusInput() || attempt > 20) {{
                clearInterval(interval);
            }}
            attempt++;
        }}, 200);
    </script>
    """,
    height=0,
)

# 前回のチェック時と入力が変わっていたら判定フラグを下ろす
if user_input != st.session_state.last_checked_input:
    st.session_state.answered = False

# Enterキー（入力確定時）の自動判定ロジック
if user_input is not None and not st.session_state.answered:
    check_ans_logic(user_input)

col1, col2 = st.columns(2)

with col1:
    if st.button("答え合わせ"):
        check_ans_logic(user_input)

with col2:
    if st.button("次の問題"):
        st.session_state.question = generate_question()
        st.session_state.answered = False
        st.session_state.result_msg = ""
        st.session_state.last_checked_input = None
        st.rerun()

# 結果表示
if st.session_state.result_msg:
    st.markdown(f'<div class="result-font" style="color: {st.session_state.result_color};">{st.session_state.result_msg}</div>', unsafe_allow_html=True)
