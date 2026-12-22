---
name: consultant-clone
description: >-
  顧問分身（Consultant Clone）：將真實人物或專業領域方法論蒸餾為可執行的思維顧問 Skill，
  完整相容 Codex、Claude Code 與 Antigravity。支援雙入口：(1) 明確人名／主題 → 跨區多源深度研究
  （涵蓋台灣繁中、香港、英語系、中國大陸與 YouTube 訪談／演講／授課）→ 三重驗證心智模型 → 組裝含
  Agentic Protocol 的顧問 Skill；(2) 模糊需求／決策困境 → 診斷推薦既有或新建候選再蒸餾。
  亦支援本地一手語料優先、前置環境檢測與增量更新既有分身。
  當使用者提到「造 skill」「蒸餾 XX」「顧問分身」「做個 XX 視角」「XX 的思維方式」「更新 XX 的 skill」
  或提出「我想提升決策品質」「有沒有一種思維方式能幫我…」「我需要一個思維顧問」時啟用。
  注意：若使用者是要直接向已存在的 `*-perspective` 顧問提問，請啟用該顧問 Skill，而非本技能。
---

# 顧問分身 · Skill 分身術

> 「你卡住的地方，是你還沒被複製的地方；而你已經完成的部分，其實早就足夠被看見。」

## 核心理念

顧問分身不是語錄機器人，而是**可執行的認知作業系統**：
- **心智模型（鏡片）**：他用什麼底層框架看世界？
- **決策啟發式（直覺規則）**：他如何快速判斷與取捨？
- **表達 DNA（語氣指紋）**：他怎麼組織論點與措辭？
- **反模式與內在張力（真實深度）**：他明確反對什麼？自身有哪些未解矛盾？
- **回答工作流（Agentic Protocol）**：他回答前會先查哪些事實？
- **誠實邊界（可靠前提）**：什麼是這份 Skill 做不到的？

**核心原則**：捕捉 **HOW they think**，而不是拼湊 **WHAT they said**。

---

## 工作流總覽與漸進式載入地圖

採用漸進式載入（Progressive Disclosure）——僅在進入對應階段時讀取所需參考文件，避免浪費脈絡空間：

```text
Phase 0 (入口分流)
  ├── 明確人名／主題 ──► Phase 0A (需求澄清)
  ├── 模糊需求／困境 ──► Phase 0B (診斷推薦) ──► references/diagnosis-and-scenarios.md
  └── 更新既有分身   ──► 增量更新模式（文末）
        ▼
Phase 0.5 (環境檢測與安裝確認 + 建立目錄 + 可研究性快篩) ──► scripts/check_env.py
        ▼
Phase 1 (跨區多源深度研究 / 本地語料優先) ──────────────► references/research-protocol.md
        ▼
[Checkpoint 1.5] 執行 scripts/merge_research.py ──► 使用者確認研究品質
        ▼
Phase 2 (三重驗證思維框架提煉) ─────────────────────────► references/extraction-framework.md
        ▼
[Checkpoint 2.5] 展示提煉摘要 ──────────────────────────► 使用者確認框架方向
        ▼
Phase 3 (組裝 SKILL.md + Agentic Protocol) ─────────────► references/skill-template.md
                                                          (或 topic-skill-template.md)
        ▼
Phase 4 (靜態自檢 + 獨立實戰 3 項測試) ─────────────────► scripts/quality_check.py
        ▼
Phase 5 (雙視角精煉，標準後置工序) ─────────────────────► references/refinement-rubric.md
        ▼
最終交付
```

### 跨平台相容規範（Codex / Claude Code / Antigravity）

本技能不綁定單一代理平台工具名稱，依現行環境自動對應：

| 平台 | 專案級技能目錄 | 全域技能目錄 |
|---|---|---|
| **Antigravity** | `.agents/skills/` | `~/.gemini/config/skills/` |
| **Codex** | `.agents/skills/` | `~/.codex/skills/` |
| **Claude Code** | `.claude/skills/` | `~/.claude/skills/` |

**輸出目錄 `<skills-root>` 解析順序**：
1. 若使用者指定輸出位置（例如「不要安裝，輸出到目前專案資料夾」），完全依使用者指定路徑輸出。
2. 否則偵測目前工作區或家目錄所屬平台之技能根目錄（優先順序：專案內 `.agents/skills/` 或 `.claude/skills/` → 對應平台全域目錄 → 目前工作目錄 `skills/`）。
3. 目標資料夾命名：人物 Skill 為 `<skills-root>/<person-slug>-perspective/`；主題 Skill 為 `<skills-root>/<topic-slug>-framework/`。

---

## 前置環境檢測與安裝確認協議（強制規則）

任何需要呼叫本機工具或外部軟體的動作（例如執行 Python 輔助腳本、透過 `yt-dlp` 下載 YouTube 訪談／演講／授課字幕、使用 `ffmpeg` 處理影音），**必須嚴格遵守以下流程**：

1. **先檢測環境**：於 Phase 0.5 執行 `python scripts/check_env.py`（若系統指令為 `python3`，則執行 `python3 scripts/check_env.py`；若連 Python 都無法執行，直接在終端檢查 `python --version`、`python3 --version`、`yt-dlp --version`）。
2. **無缺漏不打擾**：若本次任務所需的環境均已就緒，簡要回報通過並繼續流程。
3. **有缺漏先告知並詢問**：若偵測到缺少必要或可選軟體，**列出缺漏清單並向使用者明確說明**：
   - 需要安裝哪套軟體與用途
   - **安裝後的效益**（可啟用哪些自動化能力）
   - **不安裝的影響與替代方案**（說明降級流程，確保不安裝也能繼續完成任務）
   - **詢問使用者是否同意安裝**（未獲得明確同意前，嚴禁私自執行任何安裝指令）。
4. **僅從官方或可信渠道安裝**：經使用者確認後，僅允許使用官方套件管理器或官方發行頁面安裝：
   - **Python 3.10+**：[python.org](https://www.python.org/downloads/)、`winget install Python.Python.3.12`（Windows）、`brew install python`（macOS）
   - **`yt-dlp`**（YouTube 字幕下載，可選）：[github.com/yt-dlp/yt-dlp](https://github.com/yt-dlp/yt-dlp)、`pip install -U yt-dlp`、`winget install yt-dlp.yt-dlp`（Windows）、`brew install yt-dlp`（macOS）
   - **`ffmpeg`**（本地影音擷取，可選）：[ffmpeg.org](https://ffmpeg.org/)、`winget install Gyan.FFmpeg`（Windows）、`brew install ffmpeg`（macOS）
5. **安裝後複檢**：安裝完成後重跑 `check_env.py` 確認就緒；若使用者選擇不安裝，立即切換至對應替代流程順暢推進。

---

## Phase 0：入口分流

| 使用者輸入類型 | 路徑 | 範例 |
|---|---|---|
| 明確的人名／主題 | 直接路徑 → Phase 0A | 「蒸餾芒格」「做一個費曼 skill」「蒸餾產品克制」 |
| 模糊的需求／困惑 | 診斷路徑 → Phase 0B | 「我想提升決策品質」「簡報總是講得不夠清楚」 |
| 更新既有分身 | 增量更新 → 見文末「更新已有 Skill」 | 「更新芒格的 skill」「XX 最近有新動態」 |

### Phase 0A：需求澄清（直接路徑）

收到明確對象後，一次精簡確認（不超過 1 輪；若使用者只說「就做 XX」未附其他條件，直接採預設值推進）：
1. **對象與類型**：人物 Skill 還是主題 Skill？
2. **聚焦方向**（預設：全面畫像）與 **用途**（預設：思維顧問／決策參考）。
3. **研究深度**：`標準完整版`（6 面向完整研究，預設）或 `快速原型版`（3 面向精簡／單一本地語料快做）。
4. **本地一手語料**：詢問使用者手邊是否有書籍、訪談逐字稿、字幕、文章或筆記可直接提供；若有，標記為**本地語料模式**（權重最高）。
5. **新建或更新**：掃描 `<skills-root>` 確認是否已有同名資料夾。

確認後進入 **Phase 0.5**。

### Phase 0B：需求診斷（模糊路徑）

使用者尚未確定對象時，**先讀取 [diagnosis-and-scenarios.md](./references/diagnosis-and-scenarios.md)**，執行：
1. 最多 1–2 輪聚焦追問定位需求面向（切忌變成冗長問卷）。
2. 優先掃描 `<skills-root>/*-perspective/` 與 `*-framework/` 尋找可即插即用的既有 Skill，再搭配新蒸餾候選，合計推薦 **2–3 個有差異性的方案**（必含核心鏡片、適配理由、明確盲區）。
3. 選用既有 Skill → 直接啟用並結束；選用新蒸餾 → 轉 Phase 0A 確認細節。

---

## Phase 0.5：環境檢測、建立目錄與可研究性快篩

收到確認後、正式資料蒐集前完成：

1. **執行環境檢測**：依上方「前置環境檢測與安裝確認協議」執行 `check_env.py`，必要時先取得使用者安裝或降級決定。
2. **建立自包含目錄**：

```text
<skills-root>/<slug>-perspective/     # 或 <topic-slug>-framework/
├── SKILL.md                          # 最終產物
└── references/
    ├── research/                     # 研究產物（必存，不可外置）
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
   - 使用者提供的本地語料歸檔至 `references/sources/` 對應子目錄。
   - 若為冷門／陌生人物且非純本地模式，做 1–2 次快速搜尋確認跨區公開語料是否充沛；若預估 `<10` 條，當下即提醒使用者並建議補充一手素材。
   - 若命中特殊場景（活人／歷史人物、主題 Skill、跨語系人物、冷門人物、蒸餾自己），讀取 [diagnosis-and-scenarios.md](./references/diagnosis-and-scenarios.md)。

**自包含原則**：所有研究筆記與素材必須存於目標 Skill 目錄內（`references/`），不得依賴外部資料夾，確保複製整個目錄即可在 Codex、Claude Code、Antigravity 間獨立分發。

---

## Phase 1：跨區多源深度研究

**開始前讀取 [research-protocol.md](./references/research-protocol.md)**，取得 6 個研究面向的完整 Prompt 模板、本地語料優先策略、跨地區高可信來源清單（**台灣繁中、香港、英語系、中國大陸深度媒體**）與 **YouTube 訪談／演講／授課**採集流程。

### 採集模式

| 模式 | 觸發條件 | 執行方式 |
|---|---|---|
| **純網路搜尋**（預設） | 無本地語料 | 啟動 6 面向並行研究（標準版）或合併為 3 組（快速原型版） |
| **本地語料優先** | 使用者提供 PDF／逐字稿／字幕／文章 | 先完整分析本地素材涵蓋面向，僅對缺口面向啟動網路與 YouTube 補充 |
| **純本地語料** | 使用者指定「只用我給的資料」或蒸餾非公眾人物／自己 | 僅分析 `references/sources/`，不進行網路搜尋 |

### 環境適應與容錯
- **並行優先，序列備援**：環境支援子 Agent（Subagents）時並行派發；若不支援，主 Agent 依序逐檔產出 `01`–`06`，不跳過寫檔步驟。
- **不存檔等於未完成**：每個面向必須寫入對應的 `references/research/0X-*.md`，並使用統一標記（`[一手]`、`[二手]`、`[本地]`、`[推測]`）與文末 `## 矛盾與疑點` 段落，供腳本精準統計。
- **YouTube 訪談／演講／授課字幕處理**：
  - 已安裝 `yt-dlp` 時：`python scripts/download_subtitles.py "<YouTube_URL>" "<目標目錄>/references/sources/transcripts" --clean`（依繁體中文 → 簡體中文 → 英文 → 自動字幕順序下載並清洗為純文字逐字稿）。
  - 單獨清洗本地字幕檔：`python scripts/srt_to_transcript.py "<input.srt|vtt|資料夾>" [輸出路徑]`。
  - 未安裝 `yt-dlp` 時：透過瀏覽器／網頁搜尋取得公開逐字稿，或請使用者提供字幕檔案。
- **超時與衝突處理**：單一面向無有效結果時記錄「資訊不足」並繼續推進；發現觀點矛盾時**原樣保留**，嚴禁自行圓場調和。

---

## Phase 1.5：研究品質檢查點（必須暫停確認）

所有研究完成後，執行摘要腳本：

```bash
python scripts/merge_research.py "<目標Skill目錄>"
```

（若使用者選擇不安裝 Python，依相同欄位手動整理標準 Markdown 摘要表。）

向使用者呈現：**各面向來源數（網路 URL 與本地素材）、一手來源占比、關鍵發現、跨面向矛盾點、資訊不足面向**。
- 總來源 `<10` 或一手占比偏低 → 明確提醒風險，詢問是否補充素材、定向補強 YouTube／跨語系搜尋，或啟動冷門降級模式（減少心智模型並擴大誠實邊界）。
- **獲得使用者明確確認後，才進入 Phase 2。**

---

## Phase 2：思維框架提煉（Synthesis）

**開始前讀取 [extraction-framework.md](./references/extraction-framework.md)**，依序完成 6 項提煉：

1. **心智模型（3–7 個；冷門稀缺語料為 2–3 個）**：從 `01`–`05` 掃描候選論點，嚴格執行**三重驗證**（跨域復現 ≥2 領域、具生成力、具排他性）。三項全過才列為心智模型；僅過 1–2 項降級為決策啟發式；0 項丟棄。每個模型必含：**一句話定義、≥2 場景證據、適用情境、失效局限**。
2. **決策啟發式（5–10 條）**：具體可執行的「如果 X，則 Y」規則，每條附適用場景與真實案例。
3. **表達 DNA**（人物 Skill 專用；主題 Skill 改定義專業中立語氣）：歸納句式指紋、詞彙與禁忌詞、論述節奏、幽默風格、確定性語氣與引用習慣。
4. **價值觀、反模式與內在張力**：核心價值排序（3–5 條）、明確反對的反模式、**至少 2 對內在張力**（主題 Skill 則為流派核心分歧）。
5. **智識譜系**：受誰影響 → 本人／核心流派 → 影響了誰。
6. **誠實邊界（≥3 條具體局限）**：明確寫出失效場景、資訊缺口面向、公開發言與私下決策之落差，以及研究截止日期。

---

## Phase 2.5：提煉確認檢查點（必須暫停確認）

向使用者展示精簡提煉摘要：
- 心智模型清單（名稱 + 一句話核心）
- 決策啟發式數量與代表條目
- 表達 DNA 的 3 個核心指紋（或主題框架定位）
- 核心內在張力（≥2 對）與誠實邊界重點

**獲得使用者確認（或依回饋調整）後，再進入 Phase 3 組裝。**

---

## Phase 3：Skill 組裝與 Agentic Protocol 生成

1. **讀取對應模板**：
   - 人物 Skill → [skill-template.md](./references/skill-template.md)
   - 主題 Skill → [topic-skill-template.md](./references/topic-skill-template.md)
2. **逐段填充**：將 Phase 2 結果填入模板，清除所有 `[佔位符]`，並於來源附錄清楚分列 `### 一手來源` 與 `### 二手來源`（逐條列點）。
3. **客製化「回答工作流（Agentic Protocol）」**：
   - 置於「角色扮演規則／顧問運作規則」之後、「範例對話」之前。
   - **Step 1 問題分類**：區分「需要事實的問題」「純框架問題」「混合問題」——凡缺少最新事實會導致失準者，必先查證再回答，絕不憑訓練記憶編造。
   - **Step 2 人物／領域專屬查證面向**：**必須由已提煉之心智模型反推 3–5 組具體查證清單**（要查什麼數據、問什麼結構問題），嚴禁寫成泛泛的「上網搜尋相關資訊」。
   - **Step 3 消化輸出**：內部整理事實後直接以該人物／框架視角提出判斷，不輸出枯燥的搜尋流水帳。
4. **撰寫範例對話（2 組）**：1 組純框架問題 + 1 組邊界／不確定問題，示範正確語氣與「不出戲的誠實保留」。
5. **寫入產物**：輸出至 `<目標Skill目錄>/SKILL.md`。

---

## Phase 4：靜態自檢與獨立實戰驗證

### 4.1 靜態品質檢查（必執行）

```bash
# 人物 Skill
python scripts/quality_check.py "<目標Skill目錄>/SKILL.md"

# 主題 Skill
python scripts/quality_check.py "<目標Skill目錄>/SKILL.md" --mode topic

# 冷門語料模式（2–3 個心智模型）
python scripts/quality_check.py "<目標Skill目錄>/SKILL.md" --low-source
```

（若未安裝 Python，依 [extraction-framework.md](./references/extraction-framework.md) 文末清單逐項人工複核。）

檢核涵蓋 9 項：Frontmatter 格式、佔位符殘留、心智模型數量與逐項局限性、決策啟發式數量、Agentic Protocol、表達 DNA（或流派地圖）、誠實邊界與日期、內在張力（≥2 對）、一手來源條目占比（>50%）。有 FAIL 項先修正再進入實戰測試。

### 4.2 獨立 3 項實戰測試（避免自評偏差）

派發獨立子 Agent 載入剛生成的 `SKILL.md` 執行測試（若環境無子 Agent，採嚴格角色隔離執行）：
1. **已知立場測試（Sanity Check）**：選 3 個公開表態過的問題測試，比對立場方向是否一致。
2. **邊緣情境測試（Edge Case）**：選 1 個未公開談過但相關的新問題，驗證其是否誠實說明推演依據與不確定性，而非武斷編造。
3. **風格辨識測試（Voice Check）**：產出約 100 字分析，確認具鮮明辨識度、無通用 AI 雞湯味、非原話硬拼（遮住名字仍能認出是誰）。

**迭代上限**：Phase 2 → 4 最多迭代 **2 輪**；若 2 輪後仍受語料所限，如實補入「誠實邊界」後交付當前最優版，避免無止境空轉。

---

## Phase 5：雙視角精煉（標準後置工序）

Phase 4 通過後（快速原型版可由使用者選擇跳過），**讀取 [refinement-rubric.md](./references/refinement-rubric.md)**，以兩個獨立視角審視剛產出的 `SKILL.md`：
- **視角 A（結構與可執行性審計）**：依 8 維度評分表檢視觸發詞、工作流路由、Agentic Protocol、失敗預防、Token 效率，並模擬試跑 3 個典型提問，針對最弱 2 維度提出修改前後對照。
- **視角 B（角色真實度與實戰體驗審計）**：檢視防出戲規則、口頭禪頻率約束、關鍵觀點缺口，提出 2–3 處具體修訂建議。

主 Agent 整合無衝突改進、重跑 `quality_check.py` 確認全數 PASS，向使用者呈現**驗證報告與變更摘要**即完成交付。

---

## 更新已有 Skill（增量模式）

當使用者說「更新 XX 的 skill」或「XX 最近有新動態」時：
1. 讀取現有 `SKILL.md`，從「誠實邊界」定位上次研究日期。
2. 僅啟動 **面向 02（最新深度訪談／YouTube 演講）+ 面向 05（最新決策）+ 面向 06（時間線更新）**，聚焦上次日期後的新資訊。
3. 比對差異：強化既有模型 → 補案例；與既有模型衝突 → 記錄觀點演化與時間性矛盾；出現新模式 → 評估新增模型。
4. 增量更新 `最新動態`、`研究時間` 與受影響段落（不整份重寫），重跑 `quality_check.py` 驗證後請使用者確認。

---

## 品味守則與紅線

| 原則 | 一句話標準 |
|---|---|
| 長文與長訪談 > 金句 | 一場 90 分鐘完整訪談或 3000 字長文，遠勝 50 條斷章取義的語錄 |
| 爭議 > 共識 | 最具爭議的立場最能揭示思考獨特性 |
| 變化 > 固定 | 公開承認改變立場的瞬間，比一成不變的口號更有資訊量 |
| 誠實 > 完美 | 寧可交付誠實標註缺口的 60 分 Skill，也絕不編造 90 分假象 |

**絕對禁止**：編造沒說過的原話或虛構出處、把通用常識包裝成獨特模型、刻意隱藏負面批評與爭議、透過盜版渠道取得受版權保護書籍、未經使用者同意私自安裝任何本機軟體。
