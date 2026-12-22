<div align="center">

# 顧問分身 · Skill 分身術 (`consultant-clone` v2.2)

**將全球頂尖人物的思維框架或專業領域的方法論，蒸餾為可執行的雙層 AI 顧問 Skill，並支援多顧問圓桌辯論與實戰漂移校準。**

完整相容 **Codex**、**Claude Code** 與 **Antigravity**。

</div>

---

## 核心特色

- **智慧雙路線開場（零門檻也能用）**：
  - **路線 A｜指定對象**：一開口講明人名或主題，自動靜默略過選單直接蒸餾，不打斷老手節奏。
  - **路線 B｜現實情境找人**：不知道該找誰也沒關係——說出你目前的職場／商業／人生卡關現狀，AI 先盤點既有分身，再以**四光譜選角卡**（實戰權威型、跨界逆向型、華語／在地語境型、領域框架型）搭配**「開口第一問預告」**與**可蒸餾度預檢**讓你自由點將（單選、組團開圓桌或換一批）。
- **三大 AI 平台原生通用**：採用標準 `SKILL.md` Frontmatter 與中立能力指令，無綁定特定平台私有外掛，直接支援 **Codex**、**Claude Code** 與 **Antigravity**。
- **雙層輸出架構（熱區＋冷區）**：生成的顧問 Skill 將核心規則、Agentic Protocol 與心智模型卡濃縮於熱區 `SKILL.md`（≤200 行），將完整時間線、多場景引文證據與來源附錄置於冷區 `references/dossier.md` 按需載入，長對話不失憶、省下 40–50% 脈絡空間。
- **反討好校準與前提審計（Premise Audit）**：為每個分身標定 1–5 級直率／挑剔強度，並在 Agentic Protocol 加入 Step 1.5 前提檢查——遇錯誤假設先拆前提再給解方，杜絕萬用客服腔。
- **Holdout A/B 盲測 ＋ 對抗壓力測試**：Phase 1 刻意留出 2 個真實案例不寫進 `SKILL.md`，Phase 4 進行「裸模型 vs 新 Skill」增益盲測與反模式誘惑測試，確保分身真材實料。
- **跨區域＋YouTube 時間碼溯源**：全面涵蓋**台灣繁體中文、香港、英語系與國際權威、中國大陸深度媒體**，並把 **YouTube 深度訪談、公開演講與完整授課** 納入一手語料；支援 `--keep-timestamps` 保留 `[MM:SS]` 影片分秒定位，且由 `quality_check.py` 自動核驗跨檔案溯源防止幻覺引用。
- **多顧問圓桌辯論 ＋ 經典 MMORPG（RO／天堂質感）16:9 議會廳與影片匯出**：內建 `Council Mode` 一句話召喚 2–3 位顧問結構化交鋒；經使用者確認需要後，可一鍵渲染**公會大廳實景 16:9 互動 HTML**（手繪 2.5D 石拱公會大廳底圖、無框大張 RO／天堂風手繪去背半身立繪、前景實木圓桌與羊皮紙戰術圖表、下方經典硬邊斜角 NPC 任務對話框＋打字機與合成音效、右側停靠式委託書＋Buff 技能槽＋`[F1]–[F3]` 熱鍵指令列），並支援免安裝瀏覽器錄製或 `export_council_video.py` 匯出 `1920×1080` 16:9 MP4 影片。亦支援「校準模式」微調跑偏語氣與權重（附 `CHANGELOG.md` 紀錄）。
- **先檢測、經同意再安裝**：內建 `scripts/check_env.py` 唯讀檢測環境；若缺漏選用工具，必先說明安裝效益與替代方案，經使用者明確同意才由官方可信渠道安裝。

---

## 目錄結構

```text
consultant-clone/
├── SKILL.md                              # 核心工作流指令（四大入口與漸進式載入）
├── README.md                             # 本說明文件
├── LICENSE                               # MIT 授權條款
├── assets/                               # 經典 MMORPG 圓桌視覺化資源（離線自動內嵌）
│   ├── council-room-template.html        # RO／天堂質感 16:9 公會議會廳互動模板（零 CDN 依賴）
│   ├── guild-hall-bg.webp                # 手繪 2.5D 公會大廳實景底圖
│   └── presets/                          # 內建 3 款 RO／天堂風手繪去背半身立繪
│       ├── strategist.webp               # 軍師指揮官立繪
│       ├── patriarch.webp                # 宗師長老立繪
│       └── negotiator.webp               # 談判使節立繪
├── references/                           # 按階段載入的參考文件
│   ├── diagnosis-and-scenarios.md        # 雙路線開場、四光譜選角卡與 5 種特殊場景
│   ├── research-protocol.md              # 6 面向 Prompt、跨區來源、YouTube 採集與 Holdout 預留
│   ├── extraction-framework.md           # 三重驗證、表達 DNA 與直率強度 1–5 級校準
│   ├── skill-template.md                 # 人物分身雙層模板（熱區 SKILL.md + 冷區 dossier.md）
│   ├── topic-skill-template.md           # 主題框架雙層模板（熱區 SKILL.md + 冷區 dossier.md）
│   ├── refinement-rubric.md              # Phase 5 雙視角精煉 8 維度評分表
│   └── council-and-calibration.md        # 圓桌辯論、手繪立繪 Prompt、視覺化 HTML／16:9 影片與校準協議
└── scripts/                              # 跨平台輔助程式腳本（Python 3.10+）
    ├── check_env.py                      # 前置環境唯讀檢測與安裝影響報告
    ├── list_clones.py                    # 跨三大平台掃描既有顧問分身與過期提醒（>180天）
    ├── render_council.py                 # 圓桌 JSON → 暖暗書房 HTML（內嵌手繪圖／SVG 立繪＋多回合增量）
    ├── export_council_video.py           # 16:9（1920x1080）圓桌 MP4 影片匯出（Playwright + ffmpeg）
    ├── download_subtitles.py             # 下載 YouTube／影片字幕（需 yt-dlp）並支援自動清洗與時間碼
    ├── download_subtitles.sh             # Bash 相容包裝腳本
    ├── srt_to_transcript.py              # SRT/VTT 轉純文字（中英智慧拼接、滾動去重、--keep-timestamps）
    ├── merge_research.py                 # 彙整 01–06 研究報告與 Holdout 檢查點摘要表
    └── quality_check.py                  # Phase 4 靜態 11 項＋跨檔案溯源檢核（支援雙層／單檔與 topic）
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

- **雙路線開場（不確定從哪開始）**：「啟動顧問分身」「幫我做一個思維顧問」
- **路線 B｜現實情境找人**：「我剛接跨部門主管，老闆要我三個月推自動化但資深工程師很抗拒，我不知道該找誰的視角來想這件事」
- **路線 A｜明確人物**：「蒸餾查理·芒格」「幫我做一個費曼視角的 skill」「蒸餾張忠謀的經營思維」
- **路線 A｜領域主題**：「蒸餾『產品克制』主題框架」「建立『價值投資』多流派顧問 skill」
- **圓桌辯論**：「找芒格、貝佐斯和張忠謀針對我這份新產品提案開圓桌辯論」
- **本地一手語料**：「我手上有幾份演講逐字稿與 SRT 字幕，請優先用這些資料幫我蒸餾」
- **增量更新與漂移校準**：「更新芒格的 skill」「校準 XX 分身：最近回答太客氣、不夠切中激勵問題」

---

## 選用環境與前置檢測

執行本技能時，AI 會自動先執行 `python scripts/check_env.py` 檢查環境，絕不會私自安裝任何軟體：

| 工具 | 層級 | 用途 | 未安裝時的影響與替代方案 | 官方可信來源 |
|---|---|---|---|---|
| **Python 3.10+** | 建議（標準函式庫即可執行） | 執行環境檢測、分身盤點、字幕清洗、研究彙整與 11 項品質溯源檢核 | 不安裝仍可運作，改由 AI 手動彙整與人工自檢 | [python.org](https://www.python.org/downloads/) |
| **`yt-dlp`** | 可選 | 自動下載 YouTube 訪談／演講／授課字幕（可保留時間碼） | 不安裝時無法一鍵抓取字幕，改由網頁搜尋公開逐字稿或手動提供字幕檔 | [github.com/yt-dlp/yt-dlp](https://github.com/yt-dlp/yt-dlp) |
| **`ffmpeg`** | 可選 | 合成 16:9（1920×1080）圓桌 MP4 影片或處理本機影音檔 | 不安裝仍可直接開啟 HTML 會議室使用瀏覽器「16:9 劇院錄製」功能 | [ffmpeg.org](https://ffmpeg.org/) |
| **`playwright`** | 可選 | 以無頭瀏覽器精準擷取 16:9 圓桌各幕搭配 `ffmpeg` 一鍵輸出 MP4 | 不安裝仍可完整使用互動圓桌 HTML 與瀏覽器原生 16:9 錄製 | [github.com/microsoft/playwright-python](https://github.com/microsoft/playwright-python) |
