import streamlit as st
import time
import json
import os

# --- 1. LINEデザイン設定 ---
st.set_page_config(page_title="My Private LINE", page_icon="💬")
st.markdown("""
    <style>
    .stApp { background-color: #7494C0; }
    .stChatMessage { border-radius: 15px; margin-bottom: 10px; }
    </style>
    """, unsafe_allow_html=True)

# --- 2. データの保存・読み込み（個別化） ---
SAVE_FILE = "private_line_history.json"

def load_all_data():
    if os.path.exists(SAVE_FILE):
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {} # キャラごとの辞書形式で保存 {}

def save_all_data(all_messages):
    with open(SAVE_FILE, "w", encoding="utf-8") as f:
        json.dump(all_messages, f, ensure_ascii=False, indent=2)

# セッション状態の初期化
if "all_chats" not in st.session_state:
    st.session_state.all_chats = load_all_data()

# --- 3. サイドバー（友だちリスト） ---
with st.sidebar:
    st.title("友だちリスト")
    # ここで選んだ相手によって、表示される会話が切り替わります
    target_char = st.radio("トークする相手", ["公式AI", "鬼コーチ", "甘やかし猫"])
    
    # そのキャラとの会話がまだなければ空リストを作成
    if target_char not in st.session_state.all_chats:
        st.session_state.all_chats[target_char] = []
    
    st.divider()
    if st.button(f"{target_char}との履歴を削除"):
        st.session_state.all_chats[target_char] = []
        save_all_data(st.session_state.all_chats)
        st.rerun()

# --- 4. 選択されたキャラとの会話を表示 ---
current_messages = st.session_state.all_chats[target_char]

avatars = {
    "user": "https://cdn-icons-png.flaticon.com/512/1144/1144760.png",
    "公式AI": "🤖", "鬼コーチ": "🔥", "甘やかし猫": "🐾"
}

# 画面に過去の会話を出す
for msg in current_messages:
    with st.chat_message(msg["role"], avatar=avatars.get(msg["role_name"], avatars["user"])):
        st.markdown(msg["content"])

# --- 5. メインロジック ---
prompt = st.chat_input(f"{target_char}にメッセージを送る")

if prompt:
    # ユーザー側の表示
    with st.chat_message("user", avatar=avatars["user"]):
        st.markdown(prompt)
    
    # データの追加
    st.session_state.all_chats[target_char].append({"role": "user", "role_name": "user", "content": prompt})
    
    # AI側の返信（テスト用）
    with st.chat_message("assistant", avatar=avatars[target_char]):
        response_area = st.empty()
        full_response = ""
        
        replies = {
            "公式AI": f"「{prompt}」ですね。承知いたしました。",
            "鬼コーチ": f"「{prompt}」だと？もっと自分を追い込め！🔥",
            "甘やかし猫": f"「{prompt}」かニャ〜。のんびりいこうニャ🐾"
        }
        
        raw_text = replies[target_char]
        for char in raw_text:
            full_response += char
            response_area.markdown(full_response + "▌")
            time.sleep(0.04)
        response_area.markdown(full_response)

    # 履歴を保存
    st.session_state.all_chats[target_char].append({"role": "assistant", "role_name": target_char, "content": full_response})
    save_all_data(st.session_state.all_chats)