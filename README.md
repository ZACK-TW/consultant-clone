<div align="center">

# 顧問分身 · Skill 分身術 (`consultant-clone`)

**將全球頂尖人物的思維框架或專業領域的方法論，蒸餾為可執行的專屬 AI 顧問 Skill。**

完整相容 **Codex**、**Claude Code** 與 **Antigravity**。輸入人名、領域主題，或只是一個模糊的決策困境，即可完成跨語系深度研究、三重驗證心智模型提煉、表達 DNA 萃取、Agentic Protocol 查證流程建構與自動化品質檢核。

</div>

---

## 核心特色

- **三大 AI 平台原生通用**：採用標準 `SKILL.md` Frontmatter 與中立能力指令，無綁定特定平台私有外掛，直接支援 **Codex**、**Claude Code** 與 **Antigravity**。
- **跨區域＋影音一手語料**：研究來源全面涵蓋**台灣繁體中文媒體與講座、香港深度媒體、英語系與國際權威來源、中國大陸深度媒體**，並將 **YouTube 深度訪談、公開演講與完整授課** 納入核心一手語料採集。
- **雙入口與本地語料優先**：支援明確對象直接蒸餾、模糊困境診斷推薦，以及使用者提供的書籍／逐字稿／字幕優先解析。
- **先檢測、經同意再安裝**：內建 `scripts/check_env.py` 前置環境檢測；若缺少選用工具（如 `yt-dlp`），會先告知安裝效益與不安裝的替代方案，經使用者同意後才由官方可信渠道安裝。
- **可執行認知系統**：內建人物模板（`*-perspective`）與主題框架模板（`*-framework`），強制配置專屬「回答工作流（Agentic Protocol）」，遇事實問題先查證再表態。

---

## 目錄結構

```text
consultant-clone/
├── SKILL.md                              # 核心工作流指令（漸進式載入入口）
├── README.md                             # 本說明文件
├── LICENSE                               # 授權條款
├── references/                           # 按階段載入的參考文件
│   ├── diagnosis-and-scenarios.md        # 需求診斷矩陣與 5 種特殊場景處理
│   ├── research-protocol.md              # 6 面向研究 Prompt、跨區來源與 YouTube 採集規範
│   ├── extraction-framework.md           # 三重驗證方法論、表達 DNA 量化與自檢清單
│   ├── skill-template.md                 # 人物分身 Skill 標準模板（含 Agentic Protocol）
│   ├── topic-skill-template.md           # 主題框架 Skill 標準模板
│   └── refinement-rubric.md              # Phase 5 雙視角精煉 8 維度評分表
└── scripts/                              # 跨平台輔助程式腳本（Python 3.10+）
    ├── check_env.py                      # 前置環境檢測與安裝影響報告
    ├── download_subtitles.py             # 下載 YouTube／影片字幕（需 yt-dlp）並可自動清洗
    ├── download_subtitles.sh             # Bash 相容包裝腳本
    ├── srt_to_transcript.py              # SRT/VTT 轉純文字（支援中英智慧拼接與滾動字幕去重）
    ├── merge_research.py                 # 彙整 01–06 研究報告並輸出 Phase 1.5 Markdown 摘要表
    └── quality_check.py                  # Phase 4 靜態 9 項品質自檢（支援 person / topic 模式）
```

---

## 安裝方式（Codex / Claude Code / Antigravity）

直接將本倉庫 `git clone` 至對應平台的技能目錄即可使用（無須額外設定）：

### Antigravity
```bash
# 專案級
git clone https://github.com/ZACK-TW/consultant-clone.git .agents/skills/consultant-clone

# 全域（適用所有專案）
git clone https://github.com/ZACK-TW/consultant-clone.git ~/.gemini/config/skills/consultant-clone
```

### OpenAI Codex
```bash
# 專案級
git clone https://github.com/ZACK-TW/consultant-clone.git .agents/skills/consultant-clone

# 全域
git clone https://github.com/ZACK-TW/consultant-clone.git ~/.codex/skills/consultant-clone
```

### Claude Code
```bash
# 專案級
git clone https://github.com/ZACK-TW/consultant-clone.git .claude/skills/consultant-clone

# 全域
git clone https://github.com/ZACK-TW/consultant-clone.git ~/.claude/skills/consultant-clone
```

---

## 觸發範例

- **明確人物**：「蒸餾查理·芒格」「幫我做一個費曼視角的 skill」「蒸餾張忠謀的經營思維」
- **領域主題**：「蒸餾『產品克制』主題框架」「建立『價值投資』多流派顧問 skill」
- **模糊需求**：「我做商業決策總是猶豫不決，推薦一個適合我的思維顧問」
- **本地一手語料**：「我手上有幾份演講逐字稿與 SRT 字幕，請優先用這些資料幫我蒸餾」
- **增量更新**：「更新芒格的 skill」「XX 最近一年有新訪談，幫我增量更新」

---

## 選用環境與前置檢測

執行本技能時，AI 會自動先執行 `python scripts/check_env.py` 檢查環境，絕不會私自安裝任何軟體：

| 工具 | 必要程度 | 用途 | 未安裝時的影響與替代方案 | 官方可信來源 |
|---|---|---|---|---|
| **Python 3.10+** | 建議（標準函式庫即可執行） | 執行字幕清洗、研究彙整與 9 項品質自檢腳本 | 不安裝仍可運作，改由 AI 手動彙整與人工自檢 | [python.org](https://www.python.org/downloads/) |
| **`yt-dlp`** | 可選 | 自動下載 YouTube 訪談／演講／授課字幕 | 不安裝時無法一鍵抓取字幕，改由網頁搜尋逐字稿或手動提供字幕檔 | [github.com/yt-dlp/yt-dlp](https://github.com/yt-dlp/yt-dlp) |
| **`ffmpeg`** | 可選 | 處理本機影音檔與擷取音軌 | 僅影響本機無字幕影音檔的前處理，一般文字／字幕流程不受影響 | [ffmpeg.org](https://ffmpeg.org/) |
