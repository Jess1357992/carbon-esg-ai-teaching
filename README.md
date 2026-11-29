# 碳管理與 ESG AI 教學助教

配合「碳盤查、碳管理、碳經濟」課程（114 學年度第 2 學期，授課教師：歐庭嘉）開發的 Streamlit 小工具，利用 OpenAI API 依主題產生教學說明（含 YouTube 搜尋連結）、負邏輯創意思考分組任務、小組專題形成性評量出題（老師／學生看到的內容不同）。

**線上網址：** https://carbon-esg-ai-teaching-b63emg6rvaupe9qpw8xhek.streamlit.app/

---

## 這個平台是怎麼從 0 開始搭建的

以下步驟完整記錄了本平台的建置流程，供之後想做類似教學工具的人參考、照著做一遍。

### 第 0 步：準備工作

- 一個 [OpenAI 帳號](https://platform.openai.com)，並在 **Settings → Billing** 綁定信用卡、儲值一筆金額（最低約 $5 美金）。
- 一個 [GitHub 帳號](https://github.com)
- 電腦上安裝 [GitHub Desktop](https://desktop.github.com)
- 電腦上安裝 Python（建議用 conda 建立獨立環境）

### 第 1 步：在 GitHub 建立一個新的空 repository

1. 登入 [github.com](https://github.com)，右上角「+」→「New repository」
2. Repository name 建議取：`carbon-esg-ai-teaching`
3. 選 **Public**（Streamlit 免費方案只能部署 public repo）
4. 「Initialize this repository with」全部不勾
5. 點 **Create repository**

### 第 2 步：用 GitHub Desktop 把程式碼推上去

1. GitHub Desktop → **File → Add local repository...**，選放程式碼的資料夾
2. 確認資料夾裡有 `app.py`、`requirements.txt`、`.gitignore`、`.env.example`、`README.md`（**不要加入 `.env`**）
3. 左側 **Changes** 清單確認沒有出現 `.env`
4. Summary 欄位打上說明文字（例如「初版：碳管理/ESG AI 教學平台」）→ **Commit to main**
5. 點上方 **Push origin**（或第一次是 **Publish repository**），把程式碼推上 GitHub

### 第 3 步：部署到 Streamlit Community Cloud

1. 前往 [share.streamlit.io](https://share.streamlit.io)，用 GitHub 帳號登入
2. **Create app → Deploy a public app from GitHub**
3. 選 `carbon-esg-ai-teaching`、branch 選 `main`、Main file path 填 `app.py`
4. 展開 **Advanced settings**，在 **Secrets** 貼上：
   ```toml
   OPENAI_API_KEY = "sk-你的key"
   TEACHER_PASSWORD = "設定一組給老師用的密碼"
   ```
5. 點 **Deploy**，等待 1–3 分鐘安裝套件、啟動 App

部署完成後會拿到一個公開網址，任何人都能直接打開使用，不需要登入。

### 第 4 步：本機測試（選用）

```bash
conda create -n carbonai python=3.10
conda activate carbonai
pip install -r requirements.txt
```

在專案資料夾建立一個 `.env` 檔（複製 `.env.example` 改名即可），填入自己的 key，然後：

```bash
streamlit run app.py
```

瀏覽器會自動打開 `http://localhost:8501`，這個網址只有自己電腦能開。

---

## 之後要更新功能

1. 修改本機的 `app.py`
2. GitHub Desktop 會自動偵測到變更 → Commit → **Push origin**
3. Streamlit Cloud 偵測到 GitHub 有新的 commit，會**自動重新部署**，網址不會改變

## 之後要換 / 補 API Key

App 頁面右下角（或 share.streamlit.io 的 App 管理頁）→ **Settings → Secrets**，直接修改後儲存，大約 1 分鐘後生效。

---

## 功能說明

### 內容對應課程大綱

本課程大綱涵蓋：碳交易／碳權／碳關稅（CBAM）、氣候金融／CSR／ESG、循環經濟與氫能、ISO 14064 組織碳盤查、ISO 14067 產品碳足跡、碳管理、SBTi 科學基礎減碳、減碳路徑規劃、ESG 案例演練、分組專題研究。`app.py` 裡的範例主題清單（`TOPIC_EXAMPLES`）即依此設計，老師或學生可依實際週次主題輸入，也可以自行輸入其他主題。

### 角色區分（老師／學生）

側邊欄可選擇「我是：學生／老師」。選老師時需輸入 `TEACHER_PASSWORD`（存在 Secrets 裡），密碼正確才會在「小組專題形成性評量」模式看到正確答案、解釋與「小組協作評量檢核表」；學生或密碼錯誤時，只會看到題目本身，不會看到答案。

**這只是簡易的共用密碼機制，不是嚴謹的帳號權限系統**——密碼是所有老師／助教共用同一組，適合課堂使用情境，但無法防範真的想繞過限制的使用者。如果未來需要更嚴謹的帳號區隔，需要另外導入真正的登入系統。

### 老師與學生看到「同一套題目」——測驗代碼機制

老師輸入主題、產生題目時，AI 用結構化 JSON 格式一次回傳「題目＋正確答案＋解釋＋評量檢核表」，系統存成一組隨機**測驗代碼**（例如 `Q7X2K`）顯示給老師，老師把代碼分享給學生，學生輸入代碼查詢，就會看到一模一樣的題目，只是答案欄位被隱藏，避免老師、學生各自呼叫 AI 產生出不同題目。

**限制（务必知道）：** 測驗代碼存在 App 執行環境的本機磁碟，**不是**真正的雲端資料庫。免費方案的 App 閒置一段時間會自動休眠，重新啟動後磁碟內容會被清空，先前產生的代碼就會失效。建議：小考當天現場產生代碼、當天完成，不要提前太多天生成代碼給學生。

### YouTube 教學影片連結

「教學說明」模式可勾選「附上相關 YouTube 教學影片搜尋連結」。這裡刻意不讓 AI 直接生成單一影片網址，因為 LLM 常會編造出實際不存在或跟主題無關的影片連結（幻覺問題）。改用「主題關鍵字 → YouTube 搜尋結果頁」的方式（`https://www.youtube.com/results?search_query=...`），保證連結一定能正常打開，再由老師或學生自行從搜尋結果中挑選合適的影片。

## 注意事項

- 這個 App 沒有登入或流量限制機制，公開後任何拿到網址的人都能呼叫你的 OpenAI 額度，建議在 OpenAI 後台的 **Billing → Usage limits** 設定用量上限。
- API Key 一旦不小心外流（例如貼在聊天訊息、上傳到公開 repo），要立刻到 https://platform.openai.com/api-keys 刪除舊 key、重新產生一組，並更新 Streamlit Secrets。
