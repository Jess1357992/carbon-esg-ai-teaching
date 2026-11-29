# 碳管理與 ESG AI 教學助教

配合「碳盤查、碳管理、碳經濟」課程（114 學年度第 2 學期，授課教師：歐庭嘉）開發的 Streamlit 小工具，利用 OpenAI API 依主題產生教學說明（含 YouTube 搜尋連結）、負邏輯創意思考分組任務、小組專題形成性評量出題（老師／學生看到的內容不同）。

本專案是沿用「智慧型新能源管理系統（整合碳管理）」課程 AI 教學平台（[renewable-energy-ai-teaching](https://github.com/Jess1357992/renewable-energy-ai-teaching)）的架構，另外為「碳盤查、碳管理、碳經濟」這門課獨立建立的新平台，兩者互不影響。

**線上網址：** 部署完成後請填入這裡

---

## 這個平台是怎麼從 0 開始搭建的

以下步驟與舊平台（renewable-energy-ai-teaching）完全相同，只是換成新的 repo 與新的 App，供照著做一遍。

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

1. GitHub Desktop → **File → Clone repository...**，選剛建立的 `carbon-esg-ai-teaching`，Local path 指到：
   `C:\Users\Jessica Chen\Documents\GitHub\carbon-esg-ai-teaching`
2. 把 `app.py`、`requirements.txt`、`.gitignore`、`.env.example`、`README.md` 複製進這個資料夾（**不要複製 `.env`**）
3. 回到 GitHub Desktop，左側 **Changes** 清單確認沒有出現 `.env`
4. Summary 欄位打上說明文字（例如「初版：碳管理/ESG AI 教學平台」）→ **Commit to main**
5. 點上方 **Push origin**，把程式碼推上 GitHub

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

部署完成後會拿到一個公開網址，記得回來補到本文件最上面「線上網址」欄位。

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

## 功能說明

### 內容對應課程大綱

本課程大綱涵蓋：碳交易／碳權／碳關稅（CBAM）、氣候金融／CSR／ESG、循環經濟與氫能、ISO 14064 組織碳盤查、ISO 14067 產品碳足跡、碳管理、SBTi 科學基礎減碳、減碳路徑規劃、ESG 案例演練、分組專題研究。`app.py` 裡的範例主題清單（`TOPIC_EXAMPLES`）即依此設計，老師或學生可依實際週次主題輸入，也可以自行輸入其他主題。

### 角色區分（老師／學生）與測驗代碼機制

與舊平台相同：側邊欄選「老師」需輸入 `TEACHER_PASSWORD`；小組專題形成性評量採「老師產生一次題目 → 系統存一組測驗代碼 → 學生輸入代碼查詢同一套題目（不含答案）」的機制，避免老師、學生各自呼叫 AI 產生出不同題目。詳細限制（測驗代碼為暫存、App 休眠會清空）請見 `app.py` 內的註解。

### YouTube 教學影片連結

「教學說明」模式可勾選附上 YouTube 搜尋連結。同樣刻意不讓 AI 直接生成單一影片網址（避免幻覺出不存在的連結），而是用「主題關鍵字 → YouTube 搜尋結果頁」的方式。

## 注意事項

- 這個 App 沒有登入或流量限制機制，公開後任何拿到網址的人都能呼叫你的 OpenAI 額度，建議在 OpenAI 後台的 **Billing → Usage limits** 設定用量上限。
- API Key 一旦不小心外流，要立刻到 https://platform.openai.com/api-keys 刪除舊 key、重新產生一組，並更新 Streamlit Secrets。
