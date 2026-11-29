import json
import os
import random
import string
import urllib.parse

import streamlit as st
from openai import OpenAI

# =========================
# 1. 讀取 OpenAI API Key
#    - 部署在 Streamlit Community Cloud 時，會從後台的 "Secrets" 讀取
#    - 在自己電腦跑的時候，會從同資料夾的 .env 檔讀取
# =========================
api_key = None
if "OPENAI_API_KEY" in st.secrets:
    api_key = st.secrets["OPENAI_API_KEY"]
else:
    from dotenv import load_dotenv

    load_dotenv()
    api_key = os.getenv("OPENAI_API_KEY")

client = None
if api_key:
    client = OpenAI(api_key=api_key)

# 老師密碼（簡易共用密碼，用來區分老師／學生檢視內容，不是嚴謹的帳號系統）
TEACHER_PASSWORD = st.secrets.get("TEACHER_PASSWORD", os.getenv("TEACHER_PASSWORD", ""))

# =========================
# 測驗代碼儲存（讓老師產生一次題目，學生用代碼查到同一套題目）
#
# 限制：這裡用一個 JSON 檔存在 App 執行環境的本機磁碟，只在「這次 App 執行期間」有效。
# Streamlit Community Cloud 免費方案的 App 閒置一段時間會自動休眠、重新啟動後磁碟內容會被清空，
# 這時候先前產生的測驗代碼就會失效，需要老師重新產生一次。
# 建議：小考當天現場產生代碼、當天讓學生查詢完成，不要提前太多天生成代碼。
# =========================
STORE_PATH = os.path.join(os.path.dirname(__file__), "quiz_store.json")


def load_store():
    if os.path.exists(STORE_PATH):
        try:
            with open(STORE_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def save_store(store):
    with open(STORE_PATH, "w", encoding="utf-8") as f:
        json.dump(store, f, ensure_ascii=False, indent=2)


def generate_quiz_code(store, length=5):
    alphabet = string.ascii_uppercase + string.digits
    while True:
        code = "".join(random.choices(alphabet, k=length))
        if code not in store:
            return code


# =========================
# 2. 頁面基本設定
# =========================
st.set_page_config(page_title="碳管理與ESG AI 教學助教", page_icon="🌱")

# 側邊欄：角色選擇（老師／學生）
with st.sidebar:
    st.header("身分選擇")
    role = st.radio("我是：", ["學生", "老師"], index=0)
    is_teacher = False
    if role == "老師":
        pwd = st.text_input("請輸入老師密碼", type="password")
        if TEACHER_PASSWORD and pwd == TEACHER_PASSWORD:
            is_teacher = True
            st.success("已以老師身分登入")
        elif pwd:
            st.error("密碼錯誤，將以學生身分檢視")

st.title("114 學年度第 2 學期：碳盤查、碳管理、碳經濟")
st.caption("配合課程名稱｜碳盤查、碳管理、碳經濟（整合 ESG 與淨零科技）")
st.write(
    """
這是配合「碳盤查、碳管理、碳經濟」課程所開發的 AI 輔助教學工具，
依照課程的教學階段，協助老師與同學快速產出：
- **教學說明**（宏觀學習導讀，老師口吻，可附上相關 YouTube 搜尋連結）
- **負邏輯創意思考腦力激盪**（創意思考階段，含分組任務與分工建議）
- **小組專題形成性評量出題**（AI 微觀分析／期末評量階段，老師出題後給學生一組代碼查詢**同一套題目**，答案僅老師可見）
"""
)

if not api_key:
    st.error("目前讀不到 OPENAI_API_KEY，請確認 Secrets（雲端）或 .env（本機）已正確設定。")
    st.stop()

# =========================
# 3. 模式選擇
# =========================
mode = st.selectbox(
    "請選擇功能模式",
    [
        "教學說明（宏觀學習）",
        "負邏輯創意思考腦力激盪（分組任務）",
        "小組專題形成性評量（出題）",
    ],
)

lang = st.selectbox("輸出語言風格", ["繁體中文（正式）", "繁體中文（口語親切）", "中英夾雜（專業術語保留英文）"])
lang_instruction = {
    "繁體中文（正式）": "請用正式、清楚的繁體中文書寫。",
    "繁體中文（口語親切）": "請用口語、親切、像老師上課口吻的繁體中文書寫。",
    "中英夾雜（專業術語保留英文）": "請用繁體中文為主，但專業術語（如 ISO 14064、SBTi、Scope 1/2/3）保留英文原文。",
}[lang]

# 本課程常見主題，提供輸入時的參考
TOPIC_EXAMPLES = [
    "碳權與碳交易市場",
    "碳關稅（CBAM）",
    "氣候金融與 ESG 投資",
    "循環經濟與氫能",
    "ISO 14064 組織碳盤查",
    "ISO 14067 產品碳足跡",
    "SBTi 科學基礎減碳目標",
    "減碳路徑規劃",
    "CCUS 碳捕捉與封存技術",
    "聯合國永續發展目標（SDGs）",
]


def call_openai(system_content, user_prompt, json_mode=False):
    kwargs = {}
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}
    resp = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {"role": "system", "content": system_content},
            {"role": "user", "content": user_prompt},
        ],
        **kwargs,
    )
    return resp.choices[0].message.content


# =========================
# 模式 A：教學說明（宏觀學習）
# =========================
if mode == "教學說明（宏觀學習）":
    st.subheader("教學說明（宏觀學習導讀）")
    st.caption("範例主題：" + "、".join(TOPIC_EXAMPLES))
    topic = st.text_input("請輸入本週教學主題", placeholder="例如：ISO 14064 組織碳盤查")
    show_youtube = st.checkbox("附上相關 YouTube 教學影片搜尋連結", value=True)

    if st.button("產生教學說明", key="gen_a"):
        if not topic.strip():
            st.warning("請先輸入主題")
        else:
            with st.spinner("AI 生成中..."):
                system_content = (
                    "你是一位大學課程的授課教師，擅長碳管理、ESG、淨零科技領域的教學。"
                    + lang_instruction
                )
                user_prompt = (
                    f"請針對主題「{topic}」，以老師對學生講解的口吻，撰寫一段約 300-500 字的"
                    "宏觀學習導讀，內容包含：這個主題是什麼、為什麼重要（可連結碳管理、ESG、"
                    "淨零科技產業趨勢）、以及學生學習完後應該具備的基本概念。"
                )
                explanation = call_openai(system_content, user_prompt)
                st.markdown(explanation)

            if show_youtube:
                with st.spinner("搜尋相關 YouTube 關鍵字中..."):
                    try:
                        kw_system = "你是教學助理，協助老師產生多元角度的 YouTube 搜尋關鍵字。" + lang_instruction
                        kw_prompt = (
                            f"針對主題「{topic}」，請給我 5 組不同角度的 YouTube 搜尋關鍵字，"
                            "分別對應：1) 技術原理／國際標準介紹 2) 實務應用案例 3) 政策法規 "
                            "4) 產業趨勢 5) 入門科普／新手解說。"
                            '請用 JSON 格式回傳，格式為 {"keywords": ["關鍵字1", "關鍵字2", ...]}，'
                            "剛好 5 個字串，每個字串是一組可以直接拿去 YouTube 搜尋的關鍵字（可包含中文）。"
                        )
                        kw_json = call_openai(kw_system, kw_prompt, json_mode=True)
                        keywords = json.loads(kw_json).get("keywords", [])
                        if not keywords or len(keywords) < 3:
                            raise ValueError("關鍵字數量不足")
                    except Exception:
                        keywords = [
                            f"{topic} 教學",
                            f"{topic} 原理 介紹",
                            f"{topic} 案例分享",
                            f"{topic} 法規",
                            f"{topic} tutorial",
                        ]

                st.markdown("**相關 YouTube 搜尋連結：**")
                for kw in keywords:
                    url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote(kw)
                    st.markdown(f"- [{kw}]({url})")
                st.caption(
                    "提醒：為避免 AI 編造不存在的影片連結，這裡提供的是「關鍵字 → YouTube 搜尋結果頁」，"
                    "請老師或同學自行從搜尋結果中挑選適合的影片。"
                )

# =========================
# 模式 B：負邏輯創意思考腦力激盪（分組任務）
# =========================
elif mode == "負邏輯創意思考腦力激盪（分組任務）":
    st.subheader("負邏輯創意思考腦力激盪（分組任務）")
    st.caption("範例主題：" + "、".join(TOPIC_EXAMPLES))
    topic = st.text_input("請輸入專題或討論主題", placeholder="例如：企業如何因應碳關稅（CBAM）")
    group_size = st.number_input("每組人數", min_value=2, max_value=8, value=3, step=1)

    if st.button("產生負邏輯創意思考任務", key="gen_b"):
        if not topic.strip():
            st.warning("請先輸入主題")
        else:
            with st.spinner("AI 生成中..."):
                system_content = (
                    "你是一位擅長引導學生進行負邏輯（反向思考）創意發想的教學設計師，"
                    "專長領域為碳管理、ESG 與淨零科技。" + lang_instruction
                )
                user_prompt = (
                    f"主題是「{topic}」，每組有 {group_size} 人。請設計一份「負邏輯創意思考腦力激盪」任務，"
                    "內容包含：\n"
                    "1. 3-5 個刻意反向提問的問題（例如：如果完全不做碳盤查會發生什麼？如果碳權市場消失會如何？），"
                    "幫助學生從「反面」釐清問題的關鍵\n"
                    "2. 根據這些反向提問，延伸出的創意思考方向（至少 2 個）\n"
                    "3. 依組員人數建議的分工角色（例如：資料蒐集、法規彙整、簡報製作、口頭報告等），"
                    f"剛好分配給 {group_size} 個角色\n"
                    "4. 一個適合全組一起討論的開放式問題，作為課堂分組討論的收斂題目"
                )
                result = call_openai(system_content, user_prompt)
                st.markdown(result)

# =========================
# 模式 C：小組專題形成性評量（出題）
# =========================
else:
    st.subheader("小組專題形成性評量（出題）")

    if is_teacher:
        st.caption("老師模式：產生題目後會給你一組「測驗代碼」，分享給學生查詢同一套題目。")
        st.caption("範例主題：" + "、".join(TOPIC_EXAMPLES))
        topic = st.text_input("請輸入評量主題", placeholder="例如：ISO 14067 產品碳足跡")

        if st.button("產生題目（老師）", key="gen_c_teacher"):
            if not topic.strip():
                st.warning("請先輸入主題")
            else:
                with st.spinner("AI 生成中..."):
                    system_content = (
                        "你是碳管理與 ESG 課程的出題老師，擅長設計形成性評量題目。"
                        + lang_instruction
                    )
                    user_prompt = (
                        f"請針對主題「{topic}」設計一份小組專題形成性評量，並用 JSON 格式回傳，"
                        "結構如下：\n"
                        '{"intro": "簡短說明本次評量目的（2-3句）", '
                        '"quiz": [{"question": "題目", "options": ["選項1","選項2","選項3","選項4"], '
                        '"correct_index": 0, "explanation": "解釋為什麼這個答案正確"}], '
                        '"open_question": "一題開放式申論題，適合小組討論後書面回答", '
                        '"open_question_reference": "這題申論題的參考答案方向", '
                        '"rubric": "一份簡短的小組協作評量檢核表（條列式文字即可）"}\n'
                        "quiz 要恰好 5 題單選題（一個單元共 5 題），每題 4 個選項，"
                        "correct_index 是 0-3 的整數（對應第幾個選項是正確答案），"
                        "5 題之間主題／概念角度盡量不要重複。"
                    )
                    try:
                        raw = call_openai(system_content, user_prompt, json_mode=True)
                        data = json.loads(raw)

                        store = load_store()
                        code = generate_quiz_code(store)
                        store[code] = {"topic": topic, "data": data}
                        save_store(store)

                        st.success(f"測驗代碼：**{code}**（請分享給學生，用來查詢同一套題目）")
                        st.caption(
                            "提醒：此代碼存在 App 執行環境的暫時磁碟，App 休眠重啟後會失效，"
                            "建議小考當天現場產生、當天完成。"
                        )

                        st.markdown("### 評量內容（老師版，含答案）")
                        st.markdown(data.get("intro", ""))
                        for i, q in enumerate(data.get("quiz", []), start=1):
                            st.markdown(f"**第 {i} 題：{q.get('question','')}**")
                            for j, opt in enumerate(q.get("options", [])):
                                mark = "✅" if j == q.get("correct_index") else "‣"
                                st.markdown(f"{mark} {opt}")
                            st.caption(f"解釋：{q.get('explanation','')}")
                        st.markdown("### 開放式申論題")
                        st.markdown(data.get("open_question", ""))
                        st.caption(f"參考答案方向：{data.get('open_question_reference','')}")
                        st.markdown("### 小組協作評量檢核表")
                        st.markdown(data.get("rubric", ""))
                    except Exception as e:
                        st.error(f"產生失敗，請再試一次。錯誤訊息：{e}")
    else:
        st.caption("學生模式：請輸入老師給你的測驗代碼，查詢同一套題目（不含答案）。")
        code_input = st.text_input("測驗代碼", placeholder="例如：Q7X2K").strip().upper()
        if st.button("查詢測驗", key="gen_c_student"):
            store = load_store()
            record = store.get(code_input)
            if not record:
                st.error("查無此代碼，請確認代碼是否正確，或請老師確認 App 是否剛重啟過。")
            else:
                data = record.get("data", {})
                st.markdown(f"### 評量主題：{record.get('topic','')}")
                st.markdown(data.get("intro", ""))
                for i, q in enumerate(data.get("quiz", []), start=1):
                    st.markdown(f"**第 {i} 題：{q.get('question','')}**")
                    for opt in q.get("options", []):
                        st.markdown(f"‣ {opt}")
                st.markdown("### 開放式申論題")
                st.markdown(data.get("open_question", ""))
                st.caption("答案與評分檢核表僅老師可見，請依課堂指示作答後繳交。")
