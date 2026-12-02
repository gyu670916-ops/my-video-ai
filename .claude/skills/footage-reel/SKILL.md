---
name: footage-reel
description: 用使用者自己拍的手機實拍影片（民宿／房間開箱、店家、景點、旅遊導覽）剪成 30～35 秒、像頂尖旅遊部落客質感的 IG Reels：挑片剪接、防手震、暖色調色、價格開頭、中日英三語字卡、字幕、統一的旁白、背景音樂、封面與說明文字。當使用者上傳多段 .mov／.mp4 實拍素材，或說「開箱」「導覽」「民宿／房間介紹」「把這些影片剪成一支」「實拍剪輯」時使用。只有點子、沒有素材 → 用 reel-pipeline；只有錄音要做動畫 → 用 broll-video。
---

# 實拍開箱影片（footage-reel）

範例成品：`projects/osaka-kensan-minpaku/`（健杉民泊，2026-12）。新專案照它的檔案結構做。

**每一步做完都停下來，等使用者確認才往下**（CLAUDE.md 規定）。用白話回報，不講程式名詞。

## 使用者要的標準（香蕉・@banana.dailylife）

| 項目 | 標準 |
|---|---|
| 長度 | **30～35 秒**。超過就砍：資訊移到字卡和「設備一覽」，不要拉長口播 |
| 開頭 | **價格放第一個畫面**（大字，例：「一晚不用 NT$2,000」），小字放實付金額＋「價格依日期而定」。第 0 格就要有字（當縮圖） |
| 質感 | 世界頂尖旅遊部落客：防手震、暖木質色調、襯線體大標題、香檳金細線、深咖啡半透明字卡，畫面乾淨不花俏 |
| 語言 | 字卡**中文大字＋日文＋英文小字**；字幕中文＋英文 |
| 字幕 | 照使用者**實際說的話**，刪贅字（然後還有、來、GO、停頓）。辨識不清的句子不用，不要猜 |
| 聲音 | **全片同一種聲音**：口播拖慢、有現場回音、說錯的段落，請使用者重錄旁白換掉；每句音量統一 |
| 音樂 | 預設有背景音樂（說話時自動壓低），**另出一支無音樂版**讓使用者可在 IG 加熱門歌 |
| 結尾 | 「留言『關鍵字』拿連結」＋經營者資訊；民宿要放**登記番號**（例：大阪市指令 大保環第24-1293号） |
| 事實 | 價格、番號、設備、房型**一律以使用者給的資料或截圖為準**；影片講的和資料衝突時，先問，不要自己選 |

## 步驟

### 0. 準備
- 品牌：讀 `brands/<品牌>/voice.md`、`cta.json`、`compliance.md`。沒有正式品牌 → 先 brand-setup。
- 告訴使用者一次：這個流程是手動剪輯（不是工具包的標準動畫流程），成品受原始素材限制（手晃、手入鏡、廣角變形、低解析片段）。
- 建資料夾 `projects/<名稱>/`，`.gitignore` 已排除素材、中間檔、單張含人臉截圖。

### 1. 素材總覽 →【停】
```bash
bash .claude/skills/footage-reel/scripts/clips-overview.sh <上傳資料夾> <scratchpad>/clips
python3 .claude/skills/footage-reel/scripts/speech-tools.py clips <scratchpad>/clips/wav
```
看縮圖總表＋每支的口播。回報一張表：**使用者要介紹的每個重點 → 哪支影片有畫面、哪些沒有（改用字卡）**；每支口播的辨識結果，聽不清楚的標 ❓。
問清楚：品牌／帳號、CTA 關鍵字、字幕語言、交通與地點、價格、登記番號、長度。

### 2. 剪輯表 →【停】
寫 `projects/<名稱>/edl.json`（格式見範例）：每段 `src`（IMG 編號）、`in`／`out`（秒）、`speech`、`sub`［中文, 英文］、可選 `speed`（慢動作）、`hold`（停格）、`vo`／`vo_in`／`vo_out`／`vo_at`（重錄旁白）。
建議順序：**價格開頭 → 外觀＋名字 → 一樓（客廳、廚房、衛浴）→ 樓梯 → 二樓各房 → 設備一覽 → 交通 → CTA**。
```bash
python3 .claude/skills/footage-reel/scripts/speech-tools.py verify projects/<名稱> <scratchpad>/clips/wav
```
每段口播都要重新辨識，確認頭尾沒切到字、沒有贅字。給使用者看：時間表＋每段字幕＋拿掉了什麼、為什麼。

### 3. 重錄旁白（通常需要）→【停】
算每句速度（字數 ÷ 秒數）。**低於每秒 3 字、有長停頓、有現場回音或說錯** → 列出要重錄的句子、建議台詞、目標秒數。開頭價格與結尾 CTA 沒聲音時，也建議錄。
提醒：同一支手機、同一個房間、同樣距離；可多句錄在同一檔、句間停 2 秒。收到後：
```bash
python3 .claude/skills/footage-reel/scripts/speech-tools.py vo projects/<名稱> <錄音檔...>
```
把建議的 `vo_in`／`vo_out` 填進 edl.json；畫面長度跟著旁白（`out - in` ≈ `vo_out - vo_in`）。一句旁白配兩個畫面時，拆兩段、`vo_in`/`vo_out` 接續。

### 4. 剪接、調色、混音
```bash
python3 .claude/skills/footage-reel/scripts/build-base.py projects/<名稱> <上傳資料夾>      # → inputs/base.mp4、timeline.json
python3 .claude/skills/footage-reel/scripts/make-bgm.py <總秒數> projects/<名稱>/inputs/bgm.wav  # 原創 lo-fi 背景音樂
python3 .claude/skills/footage-reel/scripts/mix-audio.py projects/<名稱>                   # → inputs/base-mix.mp4（人聲統一＋音樂）
python3 .claude/skills/footage-reel/scripts/mix-audio.py projects/<名稱> --no-music        # → inputs/base-voice.mp4
```
- build-base：vidstab 防手震、暖色調色（eq＋colorbalance＋S 曲線＋銳化＋淡暗角）、1080×1920／30fps；沒口播的段落原音壓到 6%。
- mix-audio：每段人聲調到 -16 LUFS（差距要 ≤ 1 dB），同一套 EQ／壓縮；音樂在說話時自動壓低。
- 想用 AI 作曲（Higgsfield）要先報價、確認使用者點數夠且同意才用；不夠就用 make-bgm。

### 5. 字卡與字幕（Hyperframes）
```bash
cd projects/<名稱>
HYPERFRAMES_SKIP_SKILLS=1 npx -y hyperframes@0.9.19 init composition --resolution portrait --video inputs/base-mix.mp4 --skip-transcribe --skip-skills --non-interactive
rm composition/AGENTS.md
cp ../../.claude/skills/footage-reel/templates/composition.html composition/index.html
```
- 範本已有全部樣式與元件：價格開場、名字卡、章節標籤（`01 · LIVING` ＋襯線中文）、玻璃字卡（中／日／英）、設備一覽、交通、CTA＋番號、字幕（中＋英）、字幕底板。照 `timeline.json` 改每個 `section` 的 `data-start`／`data-duration`、動畫秒數、字幕，以及文字內容。
- 字型：`composition/fonts/` 需要 Noto Sans TC（repo `fonts/`）＋從 Google Fonts 下載 Noto Sans JP（500/900）、Noto Serif TC（700）、Noto Serif JP（700）。**日文一定要用 JP 字型**（TC 字型缺「駅、歩、斎」）。下載法：`curl -A "Mozilla/4.0" "https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@500"` 取出 .ttf 網址再下載。
- GSAP：`cp node_modules/gsap/dist/gsap.min.js composition/vendor/`；底片：`cp inputs/base-mix.mp4 composition/base.mp4`。

### 6. 檢查 →【停】交付
```bash
npx -y hyperframes@0.9.19 check . --at <每段中間> --caption-zone "x0=0.07;y0=0.72;x1=0.93;y1=0.83"
npx -y hyperframes@0.9.19 snapshot . --at <每段中間> --no-end -o ../storyboard/qa
npx -y hyperframes@0.9.19 render --output ../output/<名稱>-master.mp4 --fps 30 --quality high
ffmpeg -i output/<名稱>-master.mp4 -c:v libx264 -preset slow -crf 20 -c:a copy -movflags +faststart output/<名稱>-bgm.mp4
ffmpeg -i output/<名稱>-bgm.mp4 -i inputs/base-voice.mp4 -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart output/<名稱>-nomusic.mp4
python3 .claude/skills/footage-reel/scripts/speech-tools.py final output/<名稱>-bgm.mp4
```
逐張看截圖：**字卡不能蓋住正在介紹的東西**（爐子、馬桶、床），蓋到就把字卡移到牆面／天花板；字不超框、對比夠；整支重新聽寫，每句位置對、聽得清楚。
交付：有音樂版＋無音樂版（`git add -f`）、封面、說明文字，並提醒發布前確認價格與番號。

### 7. 封面與說明文字
- 封面 1080×1920：取外觀或最美的房間畫面當底，大字標題＋價格膠囊＋賣點一行；重點放在中間 y 240～1680（個人頁格子只顯示這塊），另截一張格子範圍檢查。範例：`projects/osaka-kensan-minpaku/cover/cover.html`。
- 說明文字（ig-caption 的 Job A）：第一行＝價格＋留言關鍵字；內文：房型、廚房、衛浴、交通、設備、經營者；提醒（樓梯、價格依日期）；登記番號；hashtag ≤ 5 個。存 `output/caption.txt`，全文貼在對話裡。

## 踩過的坑
- **接片段要用這次產生的清單**，不要 glob 整個資料夾（會混進上一版的舊片段，影片變兩倍長）。build-base.py 已修正。
- GSAP 不要動畫 `letterSpacing`（渲染會抖），用 `scale`／`opacity`／`y`。
- 改了總長，記得同步：根元素、`<video>`、`#subs`、`#subband`、`#handle` 的 `data-duration`，以及最後的 `tl.set({}, {}, 總長)`。
- 固定文字至少停留夠讀完（check 的 `line_unread`）；太短就延長該段、或第 0 格直接顯示。
- 價格、番號、房型是事實：影片口播講的跟收據／截圖不同時，以截圖為準並問使用者；講錯的那句改成無聲或重錄，**不要讓字幕和聲音講不同的數字**。
- 使用者的臉出現在自拍段落：單張 QA 截圖不進 Git（.gitignore 已排除），只留總表。
