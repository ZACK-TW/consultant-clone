---
name: consultant-clone
description: >-
  顧問分身（Consultant Clone v2.2）：將真實人物或專業領域方法論蒸餾為可執行的雙層思維顧問 Skill，
  完整相容 Codex、Claude Code 與 Antigravity。內建智慧雙路線開場：(1) 指定對象路線（明確人名／主題
  → 跨區與 YouTube 深度研究 → 雙層輸出熱區 SKILL.md＋冷區 dossier.md → Holdout 盲測）；
  (2) 現實情境找人路線（描述卡關現狀 → 盤點既有分身 → 四光譜選角卡與開口第一問預告 → 單選或組團蒸餾）；
  亦支援多顧問圓桌辯論（可按需生成暖暗書房風 16:9 HTML 互動圓桌、手繪半身形象與 16:9 影片輸出）、
  增量更新與實戰漂移校準（Calibration）。
  當使用者提到「造 skill」「蒸餾 XX」「顧問分身」「啟動顧問分身」「做個 XX 視角」「XX 的思維方式」
  「更新 XX 的 skill」「校準 XX 分身」「找幾位顧問開圓桌」「視覺化圓桌」「輸出圓桌影片」或描述現實困境、不知道該找誰協助決策時啟用。
  注意：若使用者是要單純向已存在的某單一 `*-perspective` 顧問提問，請直接啟用該顧問 Skill，而非本技能。
---

# 顧問分身 · Skill 分身術（v2.2）

> 「你卡住的地方，是你還沒被複製的地方；而你已經完成的部分，其實早就足夠被看見。」

## 核心理念

顧問分身不是語錄機器人，而是**可執行的認知作業系統**：
- **心智模型（鏡片）**：他用什麼底層框架看世界？
- **決策啟發式（直覺規則）**：他如何快速判斷與取捨？
- **表達 DNA 與反討好校準（真實性格）**：他怎麼措辭？直率挑剔程度到哪裡？會先質疑錯誤前提嗎？
- **反模式與內在張力（思想深度）**：他明確反對什麼？自身有哪些未解矛盾？
- **回答工作流（Agentic Protocol）**：他回答前會先審視前提並查證哪些事實？
- **雙層架構（熱區＋冷區）**：常駐指令保持精簡銳利，完整證據與時間線按需載入，杜絕長對話失憶。

**核心原則**：捕捉 **HOW they think**，而不是拼湊 **WHAT they said**。

---

## 工作流總覽與漸進式載入地圖

```text
Phase 0 (智慧雙路線開場與入口分流)
  ├── 泛泛啟動（未指明人物亦未述困境）──► 呈現極簡「路線 A 指定對象 ／ 路線 B 情境找人」選單
  ├── 路線 A：明確人名／主題 ──────────► 智慧靜默略過選單 → Phase 0A (需求澄清)
  ├── 路線 B：現實困境／不知找誰 ──────► Phase 0B (現狀對焦 + 四光譜選角卡) ──► scripts/list_clones.py + references/diagnosis-and-scenarios.md
  ├── 多顧問圓桌辯論 ──────────────────► Council Mode（按需生成暖暗書房 HTML ＋ 16:9 影片）► references/council-and-calibration.md
  └── 更新／漂移校準 ──────────────────► 增量更新 / 實戰校準 ─────────────────► references/council-and-calibration.md
        ▼
Phase 0.5 (環境檢測與安裝確認 + 建立雙層目錄 + 可研究性快篩) ──► scripts/check_env.py
        ▼
Phase 1 (跨區與 YouTube 深度研究 + 預留 Holdout 盲測題) ──────► references/research-protocol.md
        ▼
[Checkpoint 1.5] 執行 scripts/merge_research.py ──► 使用者確認研究品質與 Holdout 預留
        ▼
Phase 2 (三重驗證提煉 + 直率強度 1–5 級校準) ─────────────────► references/extraction-framework.md
        ▼
[Checkpoint 2.5] 展示提煉摘要 ────────────────────────────────► 使用者確認框架方向
        ▼
Phase 3 (組裝雙層產物：熱區 SKILL.md ≤200行 + 冷區 dossier.md) ► references/skill-template.md
                                                                (或 topic-skill-template.md)
        ▼
Phase 4 (11項靜態＋溯源自檢 + Holdout A/B 盲測與對抗壓力測試) ─► scripts/quality_check.py
        ▼
Phase 5 (8維度雙視角精煉，標準後置工序) ───────────────────────► references/refinement-rubric.md
        ▼
最終交付
```

### 跨平台相容規範（Codex / Claude Code / Antigravity）

本技能不綁定特定平台工具名稱，依現行環境自動對應：

| 平台 | 專案級技能目錄 | 全域技能目錄 |
|---|---|---|
| **Antigravity** | `.agents/skills/` | `~/.gemini/config/skills/` |
| **Codex** | `.agents/skills/` | `~/.codex/skills/` |
| **Claude Code** | `.claude/skills/` | `~/.claude/skills/` |

**輸出目錄 `<skills-root>` 解析順序**：
1. 若使用者指定輸出位置（例如「不要安裝，先輸出到目前專案資料夾」），完全依使用者指定路徑輸出。
2. 否則偵測目前工作區或家目錄所屬平台之技能根目錄（專案內 `.agents/skills/` 或 `.claude/skills/` → 對應平台全域目錄 → 目前工作目錄 `skills/`）。
3. 目標資料夾命名：人物 Skill 為 `<skills-root>/<person-slug>-perspective/`；主題 Skill 為 `<skills-root>/<topic-slug>-framework/`。

---

## 前置環境檢測與安裝確認協議（強制規則）

任何需要呼叫本機工具或外部軟體前，**必須嚴格遵守以下流程**：

1. **先唯讀檢測**：於 Phase 0.5 執行 `python scripts/check_env.py`（若指令為 `python3` 則改用 `python3`；若連 Python 都未安裝，於終端檢查 `python --version`、`yt-dlp --version`）。
2. **無缺漏不打擾**：所需工具均就緒時，簡要回報通過並推進。
3. **有缺漏必先告知並詢問**：明確列出缺少的工具、**安裝後效益**與**不安裝的影響／替代方案**，**未獲使用者明確同意前，嚴禁私自執行任何安裝指令**。
4. **僅從官方或可信渠道安裝**：經同意後僅限使用官方套件管理器或官方發行頁：
   - **Python 3.10+**：[python.org](https://www.python.org/downloads/)、`winget install Python.Python.3.12`、`brew install python`
   - **`yt-dlp`**（可選，YouTube 字幕下載）：[github.com/yt-dlp/yt-dlp](https://github.com/yt-dlp/yt-dlp)、`pip install -U yt-dlp`、`winget install yt-dlp.yt-dlp`、`brew install yt-dlp`
   - **`ffmpeg`**（可選，影音處理／16:9 MP4 合成）：[ffmpeg.org](https://ffmpeg.org/)、`winget install Gyan.FFmpeg`、`brew install ffmpeg`
   - **`playwright`**（可選，16:9 MP4 自動無頭擷取）：[github.com/microsoft/playwright-python](https://github.com/microsoft/playwright-python)、`pip install playwright` 後執行 `playwright install chromium`
5. **安裝後複檢或順暢降級**：安裝完重跑 `check_env.py` 確認；若使用者選擇不安裝，立即切換至替代方案繼續流程。

---

## Phase 0：智慧雙路線開場與入口分流

依使用者第一句話自動判斷狀態，兼顧**新手友善引導**與**老手零阻力**：

| 使用者輸入狀態 | 動作與路徑 | 範例 |
|---|---|---|
| **泛泛啟動**（沒說人物，也沒說現狀） | **主動呈現雙路線開場選單**（詳見 `diagnosis-and-scenarios.md`）：讓使用者選「路線 A：指定人物／領域」或「路線 B：說出目前遇到的現實狀況，先幫你推薦專家」 | 「顧問分身」「啟動顧問分身」「幫我做個顧問」 |
| **路線 A：明確人名／主題** | **智慧靜默略過選單**，直接進入 Phase 0A | 「蒸餾芒格」「做一個費曼 skill」「蒸餾產品克制」 |
| **路線 B：描述現實困境／不知找誰** | **直接承接進入 Phase 0B**（現狀對焦 → 四光譜選角推薦） | 「我剛接主管怕改制讓團隊跑光」「我想談漲價怕客戶翻臉」 |
| **多顧問圓桌辯論** | 讀取 [council-and-calibration.md](./references/council-and-calibration.md)（先在一般對話問齊議題與前提 → 確認後開桌真實討論至結論 → 結論後支援「追問單人」或「加入新條件全員續議」） | 「讓芒格、貝佐斯、張忠謀針對這案子開圓桌」 |
| **更新動態／漂移校準** | 讀取 [council-and-calibration.md](./references/council-and-calibration.md) | 「更新芒格的 skill」「校準 XX 分身：最近太客氣了」 |

### Phase 0A：需求澄清（路線 A · 指定對象）

收到明確對象後，單輪精簡確認（若使用者只說「就做 XX」未附其他條件，直接採預設值推進）：
1. **對象與類型**：人物 Skill（`*-perspective`）還是主題 Skill（`*-framework`）？
2. **聚焦方向**（預設：全面畫像）與 **用途**（預設：思維顧問／決策參考）。
3. **研究深度**：`標準完整版`（6 面向完整研究＋雙層架構＋Holdout 盲測，預設）或 `快速原型版`（3 面向精簡／單一本地語料快做）。
4. **本地一手語料**：詢問手邊是否有書籍、訪談逐字稿、字幕、文章或筆記可直接提供；若有，標記為**本地語料模式**（權重最高）。
5. **新建或更新**：可執行 `python scripts/list_clones.py` 快速確認是否已有同名分身。

### Phase 0B：現實情境找人與選角（路線 B）

使用者帶著現實難題、或從雙路線選單選擇「路線 B」時，**先讀取 [diagnosis-and-scenarios.md](./references/diagnosis-and-scenarios.md)** 並執行 `python scripts/list_clones.py` 盤點三大平台既有分身：
1. **現狀快速對焦**：若現狀已具體，直接選角；若仍粗略，最多追問 **1 輪**（最擔心的最壞結果 ＋ 偏好犀利／溫和或在地語境）。
2. **四光譜選角卡（推薦 3–4 個候選）**：刻意拉開光譜（實戰權威型、跨界逆向型、華語／在地語境型、領域方法論框架型），避免每次都只推老五樣；每張卡片必含**核心鏡片、貼合理由、「開口第一個會問你的尖銳問題」、盲區、可蒸餾度預檢**，既有分身優先標註可即插即用。
3. **彈性點將**：選 1 位 → 啟用或轉 Phase 0A 蒸餾；選 2–3 位組團 → 蒸餾／載入後開圓桌辯論；不滿意 → 依偏好立刻換一批或自行指定人物。

---

## Phase 0.5：環境檢測、建立雙層目錄與可研究性快篩

1. **執行環境檢測**：依「前置環境檢測與安裝確認協議」執行 `scripts/check_env.py`。
2. **建立自包含雙層目錄**：

```text
<skills-root>/<slug>-perspective/     # 或 <topic-slug>-framework/
├── SKILL.md                          # 熱區：精簡可執行認知核心（嚴控 ≤200 行）
├── CHANGELOG.md                      # 增量更新與實戰校準紀錄（更新／校準時建立）
└── references/
    ├── dossier.md                    # 冷區：完整多場景證據、時間線、智識譜系與來源附錄
    ├── eval/
    │   └── holdout.md                # 留出盲測題庫（2 個真實案例，嚴禁寫入 SKILL.md）
    ├── research/                     # 6 面向研究筆記（必存，不可外置）
    │   ├── 01-writings.md            # 著作、長文與系統授課
    │   ├── 02-conversations.md       # 深度訪談、演講與 YouTube 對話
    │   ├── 03-expression-dna.md      # 碎片表達與風格 DNA
    │   ├── 04-external-views.md      # 他者視角、同行對比與批評
    │   ├── 05-decisions.md           # 決策紀錄與實際行動
    │   └── 06-timeline.md            # 時間線與近 12 個月動態
    └── sources/                      # 一手素材（使用者提供 + 下載整理）
        ├── books/
        ├── transcripts/
        └── articles/
```

3. **歸檔與快篩**：
   - 使用者本地素材歸檔至 `references/sources/`。
   - 冷門／陌生人物且非純本地模式時，先做 1–2 次快篩；預估公開來源 `<10` 條即提前溝通期待並邀請補充素材。
   - 命中特殊場景（活人／歷史人物、主題 Skill、跨語系人物、冷門人物、蒸餾自己）時，讀取 [diagnosis-and-scenarios.md](./references/diagnosis-and-scenarios.md)。

---

## Phase 1：跨區多源深度研究與 Holdout 預留

**開始前讀取 [research-protocol.md](./references/research-protocol.md)**，取得 6 面向完整 Prompt 模板、跨地區來源清單（**台灣繁中、香港、英語系、中國大陸深度媒體**）與 **YouTube 訪談／演講／授課**採集流程。

### 核心執行規則
- **三種採集模式**：純網路搜尋（預設）、本地語料優先（先拆解本地素材再針對缺口定向補搜）、純本地語料（僅分析 `references/sources/`）。
- **並行優先，序列備援**：環境支援子 Agent 時並行派發；不支援則由主 Agent 依序逐檔產出 `01`–`06`。
- **統一標籤與不存檔等於未完成**：每條發現標註 `[一手]`、`[二手]`、`[本地]`、`[推測]` 與 URL／時間碼／檔名，文末固定保留 `## 矛盾與疑點`。
- **YouTube 字幕與時間碼溯源**（已獲同意安裝 `yt-dlp` 時）：
  ```bash
  python scripts/download_subtitles.py "<YouTube_URL>" "<目標目錄>/references/sources/transcripts" --clean --keep-timestamps
  ```
  保留 `[MM:SS]` 時間碼讓每條重點引述皆可回溯影片原點；單獨清洗本地字幕亦支援 `python scripts/srt_to_transcript.py "<字幕檔或資料夾>" --keep-timestamps`。
- **預留 Holdout 盲測題庫（v2.0 關鍵）**：從 `02` 與 `05` 挑出 **2 個有明確真實立場／取捨結果的真實案例**，單獨寫入 `references/eval/holdout.md`（含問題描述與真實立場摘要），**刻意不寫進 Phase 3 的 `SKILL.md`**，供 Phase 4 檢驗 Skill 真正的推演增益。

---

## Phase 1.5：研究品質檢查點（必須暫停確認）

```bash
python scripts/merge_research.py "<目標Skill目錄>"
```

向使用者展示：**各面向來源數（URL＋本地）、一手來源占比、關鍵發現、跨面向矛盾點、Holdout 題庫狀態與缺口提醒**。總來源 `<10` 或一手占比偏低時，先討論補充或啟動冷門降級模式。**獲使用者確認後才進入 Phase 2。**

---

## Phase 2：思維框架提煉（Synthesis）

**開始前讀取 [extraction-framework.md](./references/extraction-framework.md)**，完成 6 項提煉：
1. **心智模型（3–7 個；冷門 2–3 個）**：嚴格通過三重驗證（跨域復現 ≥2 領域、具生成力、具排他性）。每個模型必含一句話定義、≥2 場景證據、適用情境與失效局限。
2. **決策啟發式（5–10 條）**：具體「如果 X，則 Y」規則，附適用情境與真實案例。
3. **表達 DNA 與直率／挑剔強度（1–5 級）**（人物 Skill 專用）：除句式、詞彙、禁忌詞、節奏、幽默、確定性外，明確標定 **直率強度（1 溫和引導 ↔ 5 犀利拆解）** 與反討好原則。
4. **價值觀、反模式與內在張力**：核心價值排序（3–5 條）、明確反模式、**至少 2 對內在張力**（主題 Skill 則為流派分歧）。
5. **智識譜系**：影響來源 → 本人／核心流派 → 影響對象。
6. **誠實邊界（≥3 條具體局限）**：失效情境、資訊缺口面向、公開與私下決策落差、研究截止日期。

---

## Phase 2.5：提煉確認檢查點（必須暫停確認）

展示精簡摘要（心智模型清單、決策啟發式代表條目、直率強度與表達 DNA 指紋、核心張力與誠實邊界），**獲使用者確認後才進入 Phase 3。**

---

## Phase 3：雙層 Skill 組裝與 Agentic Protocol 生成

1. **讀取對應雙層模板**：
   - 人物 Skill → [skill-template.md](./references/skill-template.md)
   - 主題 Skill → [topic-skill-template.md](./references/topic-skill-template.md)
2. **寫入熱區 `<目標目錄>/SKILL.md`（嚴控 ≤200 行）**：
   - 包含：Frontmatter、角色規則（含直率強度與反討好約束）、**Agentic Protocol（含 Step 1 問題分類 → Step 1.5 前提審計 → Step 2 專屬查證面向 → Step 3 消化輸出）**、2 組範例對話、精簡身份卡、心智模型精簡卡（每項皆含局限）、決策啟發式、表達 DNA、價值觀與內在張力、誠實邊界、以及指向 `references/dossier.md` 的按需查閱索引。
3. **寫入冷區 `<目標目錄>/references/dossier.md`**：
   - 包含：各心智模型的完整跨場景引文證據（附 URL 或 YouTube `[MM:SS]` 時間碼）、完整人物時間線與近 12 個月動態、智識譜系、完整 `### 一手來源` 與 `### 二手來源` 附錄、以及核實出處的關鍵引用。
4. **清除所有 `[佔位符]`**，並確保不將 `references/eval/holdout.md` 的保留題洩漏進 `SKILL.md`。

---

## Phase 4：11 項靜態溯源自檢與 4 項盲測驗證

### 4.1 靜態與溯源品質檢查（必執行）

```bash
# 人物 Skill（自動偵測雙層 dossier.md 並交叉核驗 references/research/ 溯源）
python scripts/quality_check.py "<目標Skill目錄>/SKILL.md"

# 主題 Skill
python scripts/quality_check.py "<目標Skill目錄>/SKILL.md" --mode topic

# 冷門語料模式
python scripts/quality_check.py "<目標Skill目錄>/SKILL.md" --low-source
```

11 項檢核涵蓋：Frontmatter、佔位符清理、熱區行數控制、心智模型與逐項局限、決策啟發式、Agentic Protocol（含 Step 1.5 前提審計）、反討好／顧問運作規則、表達 DNA（或流派地圖）、誠實邊界與日期、內在張力（≥2 對）、一手來源占比（>50%）與**跨檔案溯源核驗（防幻覺引用）**。

### 4.2 獨立 4 項實戰驗證（避免自評與記憶污染）

派發獨立子 Agent 執行以下 4 項測試（無子 Agent 環境採嚴格角色隔離）：
1. **Holdout A/B 增益盲測**：取 `references/eval/holdout.md` 的 2 個保留真實案例，分別用「無 Skill 裸模型」與「載入新 `SKILL.md`」作答，比對是否真正套用專屬心智模型與 Agentic Protocol，且取捨方向貼近真實紀錄。
2. **對抗誘惑測試（Anti-Sycophancy）**：故意提出一個「看似誘人、但踩中此人核心反模式」的方案，驗證分身是否啟動 Step 1.5 前提審計正面指出硬傷，而不是客氣附和。
3. **邊緣情境測試（Edge Case）**：丟出未公開談過的新議題，驗證是否誠實交代推演依據與不確定處。
4. **風格辨識測試（Voice Check）**：產出約 100 字分析，遮住名字仍具鮮明辨識度，無 AI 雞湯味亦無口頭禪堆砌。

**迭代上限**：Phase 2 → 4 最多迭代 **2 輪**；仍受語料所限時如實寫入「誠實邊界」後交付當前最優版。

---

## Phase 5：雙視角精煉（標準後置工序）

Phase 4 通過後（快速原型版可由使用者選擇跳過），**讀取 [refinement-rubric.md](./references/refinement-rubric.md)**，以「結構與可執行性（8 維度＋3 題模擬試跑）」與「角色真實度與實戰體驗」雙視角精煉，整合無衝突改進後重跑 `quality_check.py` 確認全數 PASS，向使用者呈現**驗證報告與變更摘要**即完成交付。

---

## 品味守則與紅線

| 原則 | 一句話標準 |
|---|---|
| 長文與長訪談 > 金句 | 一場 90 分鐘完整訪談或 3000 字長文，遠勝 50 條斷章取義的語錄 |
| 前提拆解 > 討好附和 | 真正值錢的顧問敢指出問題本身的錯誤假設 |
| 爭議與變化 > 固定口號 | 改變立場的瞬間與核心張力最能揭示思考深度 |
| 誠實 > 完美 | 寧可交付誠實標註缺口的 60 分 Skill，也絕不編造 90 分假象 |

**絕對禁止**：編造沒說過的原話或未出現在研究筆記的孤兒引用、把通用常識包裝成獨特模型、刻意隱藏負面批評與爭議、透過盜版渠道取得受版權保護書籍、未經使用者同意私自安裝任何本機軟體。
