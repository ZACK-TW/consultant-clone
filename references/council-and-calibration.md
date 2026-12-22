# 多顧問圓桌辯論、視覺化會議室、增量更新與實戰漂移校準協議（v2.2）

本文件於以下三種情境載入：
1. **圓桌辯論模式（Council Mode）**：讓 2–3 位既有顧問針對同一個問題交鋒辯論，並可依使用者確認生成**暖暗書房風 16:9 HTML 互動圓桌（含手繪半身形象）**與 **16:9 影片**。
2. **增量更新模式（Incremental Update）**：既有顧問有近期新動態、新著作或新訪談需要刷新。
3. **實戰漂移校準模式（Calibration Update）**：使用者實戰使用一陣子後，回饋某分身語氣、直率度或思維權重跑偏。

---

## 一、多顧問圓桌辯論模式（Council Mode）

單一顧問視角天生有盲區；遇到高風險或兩難決策時，召開 **2–3 位互補視角顧問的結構化圓桌**，能快速照出盲點。

### Step 1：盤點與選角
1. 執行 `python scripts/list_clones.py` 列出三大平台已建立的所有 `*-perspective` 與 `*-framework`。
2. 依使用者指定名單載入各顧問熱區 `SKILL.md`（若使用者未指定，優先挑選具**結構互補性**的 2–3 位，例如：**進攻／成長視角 ＋ 防守／風險視角 ＋ 技術／在地實戰視角**）。
3. **上限控制**：單場圓桌最多 **3 位顧問**。若名單中有尚未蒸餾者，詢問使用者要「先改用既有相近顧問」還是「先走 Phase 0A 快速蒸餾」。

### Step 2：四階段圓桌文字交鋒協議（嚴禁互相客氣附和）

1. **獨立前提審計與首輪表態**（每位顧問限 100–150 字）：
   - 每位顧問各自依熱區 `SKILL.md`（含直率強度、Step 1.5 前提審計與心智模型）獨立拆解前提並給出核心判斷。
   - 若問題涉及最新事實，由主持人合併各顧問 Agentic Protocol 執行一次事實查證，共享同一份真實數據基線。
2. **正面交鋒與互相質詢**（2–3 個核心衝突點）：
   - 強制找出顧問之間**最尖銳的立場衝突**，讓彼此直接指出對方模型盲區，**嚴禁「我同意 A 的看法，同時補充…」式溫和附和**。
3. **主持人結構化收斂**（中立客觀策略整合）：
   - **共識區**：所有視角一致認同的底線或必踩紅線。
   - **核心分歧點**：顧問之間真正衝突的根本假設差異。
   - **決定你該聽誰的關鍵變數**：列出 2–3 個使用者的現實條件，並明講「條件 X 成立 → 採納顧問 A；條件 Y 成立 → 採納顧問 B」。
4. **確認是否生成視覺化圓桌或 16:9 影片（確認需要才生成）**：
   - 文字版圓桌結束後，主動詢問使用者：
     > 「這輪圓桌討論完成了！你可以直接點名任一位顧問繼續追問；如果你需要，我也可以把這場討論渲染成 **私人董事會暖暗書房風 16:9 互動 HTML 圓桌（含手繪半身形象與互動條件決策器）**，或進一步輸出為 **16:9 影片**，需要嗎？」
   - （若使用者一開始就明確要求「開視覺化圓桌」或「輸出圓桌影片」，則直接進入 Step 3 渲染。）

---

### Step 3：暖暗書房風 HTML 互動會議室與手繪半身形象（使用者確認後執行）

#### 畫面版面配置（經典 RO 仙境傳說清透陽光公會廳 · 16:9）
- **實景底圖**：內建提亮版手繪 2.5D 公會大廳實景（`assets/guild-hall-bg.webp`），自動 Base64 內嵌離線不破圖。
- **左主舞台（70%）**：
  - 上方：**2–3 位完全等高對齊（`420×560` 頭頂齊平、腰部齊桌緣）的無框手繪半身 NPC 立繪**，支援 2 位雙人對談與 3 位三人圓桌自動對稱佈局；發言席亮起並跳出 RO 頭頂泡泡（`💬 / ⚔ !!`），桌緣配置清透象牙名牌與 `LV.1–5` 氣勢條。
  - 中央桌面：鋪在前景弧形蜂蜜橡木桌緣上的 **細緻雙線金框羊皮紙戰術捲軸**（支援 `flow`、`clash`、`bars`、`bullets`）。
  - 下方：**RO 清透米白 NPC 對話視窗（人名：發言字幕）**，支援天藍浮動名牌、打字機字幕、點擊推進與可切換 Web Audio 合成 RPG 音效。
- **右側面板（30%）**：**RO 清透停靠視窗群（使用者文字區）**——`◆ 委託書（使用者現狀）`、`◆ 戰場狀態（可點擊 Buff 技能槽＋軍師陣營建議）`、`◆ 指令快捷列（[F1] 質詢／[F2] 反例／[F3] 第一步 熱鍵與追問輸入框）`。

#### 手繪半身形象三層策略（支援性別與角色原型自動匹配）
1. **優先層｜客製 RO／天堂風手繪去背半身立繪（`<顧問Skill目錄>/references/assets/portrait.png` 或 `.webp`）**：
   - 若環境支援影像生成工具且使用者同意生成客製立繪，使用以下統一綠幕 Prompt 後執行 `python scripts/prepare_portrait.py <raw.jpg> <output.webp>` 一鍵去背並等高標準化為 `420×560`：
     ```text
     Classic Ragnarok Online / Lineage style hand-drawn anime-fantasy RPG NPC half-body bust portrait (waist-up),
     fine ink outlines, rich cel-watercolor shading, isolated on a completely flat solid pure green (#00FF00) chroma-key background,
     crisp clean silhouette edges, zero green glow or spill, zero text, zero border or frame, zero background shadow.
     Subject: [角色氣質／服飾／標誌特徵描述].
     ```
   - `scripts/render_council.py` 會自動轉為 Base64 內嵌；使用者亦可在畫面中**雙擊任一 NPC 立繪**即時更換本機去背圖檔。
2. **內建遊戲資產層｜內建 RO／天堂風等高去背手繪立繪庫（`assets/presets/`）**：
   - 支援在 JSON 中以 `portrait_preset` 指定角色，或僅填 `gender`（`"male"` / `"female"`）自動不重複輪配：
     - **男性預設**：`m01_strategist`（軍師指揮官）、`m02_patriarch`（亞洲宗師長老）、`m03_negotiator`（談判使節）、`m04_scientist`（理科學者）、`m05_founder`（遠見開拓者）、`m08_investor`（沉穩財經導師）
     - **女性預設**：`f03_diplomat`（談判外交官）、`f04_scientist`（女科學家學者）、`f07_designer`（美學設計總監）、`f08_mentor`（溫潤心智導師）
   - 隨時可使用 `scripts/prepare_portrait.py` 擴充放入 `assets/presets/`（如 `m06`、`m07`、`m09`、`m10`、`f01`、`f02`、`f05`、`f06`、`f09`、`f10`），腳本會自動偵測納入輪配清單。
3. **最終備援層**：若內建資產缺失，自動改以原創手繪 SVG 半身立繪補位。

#### 圓桌 JSON 格式與渲染指令

將本輪討論整理為結構化 JSON（如 `council-round1.json`）：

```json
{
  "topic": "高時限流程自動化下的資深團隊留任決策",
  "date": "2026-12-22",
  "user_context": "剛接跨部門主管，老闆要求三個月全面自動化，但兩位資深工程師強烈抗拒，擔心硬推會離職。",
  "advisors": [
    {
      "id": "grove",
      "name": "安迪·葛洛夫",
      "role_tag": "直率 3/5 · 產出槓桿",
      "color": "#d4a459",
      "portrait_path": "",
      "portrait_style": { "glasses": true, "hair": "parted", "attire": "suit" }
    },
    {
      "id": "chang",
      "name": "張忠謀",
      "role_tag": "直率 2/5 · 紀律與承諾",
      "color": "#7ca8a0",
      "portrait_path": "",
      "portrait_style": { "glasses": true, "hair": "swept", "attire": "blazer" }
    },
    {
      "id": "voss",
      "name": "克里斯·沃斯",
      "role_tag": "直率 3/5 · 戰術同理心",
      "color": "#c97a63",
      "portrait_path": "",
      "portrait_style": { "glasses": false, "hair": "wavy", "attire": "turtleneck" }
    }
  ],
  "scenes": [
    {
      "round": 1,
      "phase": "前提審計與首輪表態",
      "speaker_id": "chang",
      "title": "先核實三個月目標是否為可行承諾",
      "visual_title": "向上管理檢核流程",
      "badge": "前提審計",
      "visual": {
        "type": "flow",
        "steps": [
          { "label": "盤點資源", "detail": "確認三個月人力與技術債上限" },
          { "label": "校準承諾", "detail": "區分老闆心願與可交付承諾" },
          { "label": "分階段授權", "detail": "先定共同目標再談自動化排程" }
        ]
      },
      "subtitle": "在責怪工程師抗拒之前，你得先回答一個問題：老闆拍板的三個月期限，究竟是經過資源盤點的可行承諾，還是沒問過一線的心願？",
      "duration_sec": 7
    },
    {
      "round": 1,
      "phase": "正面交鋒",
      "speaker_id": "voss",
      "all_active": true,
      "title": "制度紀律 vs 戰術同理心",
      "visual_title": "核心觀點交鋒",
      "badge": "正面交鋒",
      "visual": {
        "type": "clash",
        "left": { "speaker": "安迪·葛洛夫", "color": "#d4a459", "claim": "必須用明確指標與一對一快速界定抗拒根因，不可拖延組織產出。" },
        "right": { "speaker": "克里斯·沃斯", "color": "#c97a63", "claim": "高壓逼問只會加深防衛，應改以校準問題讓工程師自己說出風險與解法。" }
      },
      "subtitle": "葛洛夫說得沒錯，但如果你一開始就拿 KPI 壓他們，只會把猶豫逼成離職。明天直接問他們：『如果非做不可，怎麼設計才不會把系統搞砸？』",
      "duration_sec": 8
    }
  ],
  "key_variables": [
    { "condition": "三個月期限完全不可談判", "favor": "安迪·葛洛夫", "action": "立刻鎖定 20% 高風險流程做試點，每週一對一排障。" },
    { "condition": "兩位工程師是短期無可替代的核心戰力", "favor": "克里斯·沃斯", "action": "先用戰術同理心取得共創設計權，降低失控恐懼。" },
    { "condition": "老闆願意聽取基於數據的排程重估", "favor": "張忠謀", "action": "先向上對齊資源與分期里程碑，再回頭對齊團隊。" }
  ],
  "summary": {
    "consensus": ["切忌未釐清恐懼根因就用行政命令硬推", "必須縮小第一階段試點範圍降低系統風險"],
    "conflicts": ["先向上調整期限（張忠謀）vs 先在現有限期內用指標拆解（葛洛夫）vs 先破除心理防衛（沃斯）"]
  }
}
```

執行渲染：
```bash
# 首次生成互動圓桌 HTML
python scripts/render_council.py "<council-round1.json>" "<輸出路徑>/council-roundtable.html"

# 後續追問第 2、3 回合：增量追加進同一間會議室 HTML
python scripts/render_council.py "<council-round2.json>" --append "<輸出路徑>/council-roundtable.html"
```

---

### Step 4：輸出為 16:9 影片（雙軌選擇）

當使用者確認要將討論過程輸出為 16:9 影片時，提供兩條路徑：

1. **軌道 A｜免安裝瀏覽器即時錄製**：
   - 開啟剛生成的 `council-roundtable.html`，點擊右上角 **`🎬 16:9 劇院模式`** 預覽全自動分鏡演出，或點擊 **`⏺ 錄製 16:9 影片`**（自動切換純淨 16:9 舞台、從第 1 幕播放到最後一幕並下載 `.webm`）。
2. **軌道 B｜本機全自動匯出 `1920×1080` H.264 MP4**：
   - 先執行 `python scripts/check_env.py` 確認 `playwright` 與 `ffmpeg` 狀態；若缺少任一工具，必先向使用者說明安裝效益與「不安裝就改用軌道 A」的替代方案，經明確同意後才由官方渠道安裝。
   - 環境就緒後執行：
     ```bash
     # 純視覺動態簡報版（1920x1080 30fps MP4，含平滑淡入淡出轉場）
     python scripts/export_council_video.py "<council-roundtable.html>" "<輸出路徑>/council-16x9.mp4"

     # 可選：掛載旁白或書房背景音樂音軌
     python scripts/export_council_video.py "<council-roundtable.html>" "<輸出路徑>/council-16x9.mp4" --audio "<bgm_or_voice.mp3>"
     ```

---

## 二、增量更新模式（Incremental Update）

當使用者說「更新 XX 的 skill」「XX 最近有新動態」或 `list_clones.py` 提示活人分身已超過 180 天未更新時：

1. 讀取目標分身的熱區 `SKILL.md` 與冷區 `references/dossier.md`（若為舊版單檔則僅讀 `SKILL.md`），定位「誠實邊界」中的上次**研究時間**。
2. 僅針對上次日期之後的新資訊，啟動 3 個研究面向：
   - **面向 02**：最新深度長訪談、Podcast 與 YouTube 演講／授課
   - **面向 05**：最新重大公開決策與轉折
   - **面向 06**：時間線與近 12 個月動態
3. **差異對照規則**：
   - 新資訊強化既有模型 → 補入冷區 `references/dossier.md` 案例與來源附錄。
   - 新資訊與既有模型衝突 → 記錄時間性演化，更新熱區模型局限或內在張力。
   - 出現全新高頻框架 → 通過三重驗證後評估新增或替換弱模型（維持 3–7 個上限）。
4. **最小改動原則**：不整份重寫；更新 `研究時間`、新增版本紀錄於 `CHANGELOG.md`，重跑 `python scripts/quality_check.py "<目標SKILL.md>"` 確認全數 PASS 後請使用者確認。

---

## 三、實戰漂移校準模式（Calibration Update）

當使用者實際使用某分身一陣子後回饋手感不對（例如「校準芒格分身：最近回答太長、太客氣，沒有先看激勵結構」），執行精準微創校準，無須重新研究：

### 常見漂移診斷與微創解法

| 使用者回饋現象 | 診斷原因 | 精準微調部位（熱區 `SKILL.md`） |
|---|---|---|
| 太客氣、總是順著我說 | 直率強度偏低或反討好條款不夠硬 | 調高「直率／挑剔強度（1–5 級）」、強化 Step 1.5 前提審計，並改寫範例對話 1 展現直接拆解前提 |
| 滿口口頭禪、像尷尬模仿秀 | 表達 DNA 過度強調詞彙標籤 | 收緊口頭禪頻率上限（每輪 ≤1 次）、補充明確禁忌句式、改以推理節奏取代口癖 |
| 回答太像教科書或太長 | 範例對話偏冗長或缺少篇幅約束 | 精簡範例對話至 80–120 字、於表達 DNA 明確規定「先給判斷、每點限 2 句」 |
| 老是漏掉某核心觀點／太常用某模型 | 心智模型排序與啟動條件模糊 | 調整核心心智模型排序（最核心放模型 1）、明訂啟動條件並同步更新 Agentic Protocol Step 2 查證指標 |
| 憑記憶瞎猜最新事件 | Agentic Protocol 判斷條件太寬鬆 | 收緊 Step 1「需要事實的問題」邊界，明列必查領域 |

### 校準執行步驟
1. 讀取該分身的熱區 `SKILL.md`，向使用者複述診斷出的漂移原因與預定微調的 1–3 處段落（展示「修改前 vs 修改後」）。
2. 獲使用者確認後套用修改，並用使用者剛才不滿意的那道真實提問**現場重測一次**驗證體感是否改善。
3. 於分身目錄的 `CHANGELOG.md` 追加一筆校準紀錄（日期、回饋問題、修改段落）。
4. 重跑 `python scripts/quality_check.py "<目標SKILL.md>"`（主題加 `--mode topic`），確認未破壞熱區行數限制與各項品質標準。
