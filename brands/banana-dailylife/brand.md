# brand.md：香蕉（banana.dailylife）

風格：**活潑可愛**（2026-12-04 使用者要求：顏色、字體活潑可愛一點）

## 配色（覆蓋 design-system.md 的 token）

淺色底＋可可棕字，和 design-system 預設的深色底相反。

| Token | 色碼 | 用途 |
|---|---|---|
| `--bg` | `#FFF3D6` | 奶油色底 |
| `--ink` | `#4A3428` | 可可棕：主要文字、所有外框線、色塊上的文字 |
| `--r1` | `#FF7B7B` | 草莓粉紅：提醒、光圈、✕／？徽章 |
| `--r2` | `#FFB36B` | 橘：次要強調 |
| `--r3` | `#FFD23F` | 香蕉黃：**本集主角** |
| `--r4` | `#8CCBEA` | 天空藍：中性、對照組 |
| `--muted` | `#8A6F5C` | 註腳、出處 |
| `--hi` | `#FFFFFF` | 白色卡片、膠囊底 |

## 字型與造型

- 字型：**jf open 粉圓**（`fonts/jf-openhuninn-2.1.ttf`，SIL OFL 1.1，可商用，授權見 `fonts/OFL-jf-openhuninn.txt`），emoji 照用 Noto Color Emoji。
- 粉圓只有一種粗細：標題加 3px 描邊、大字與卡片字加 1.5px 描邊，看起來比較飽滿。
- 卡片、色條、膠囊都是**白底或色塊＋可可棕粗外框**（5～6px），圓角加大（48px 以上）。
- 強調光圈用草莓粉紅，不用白色（淺底上看不到）。
- 範本：`projects/kix-cash-tax-refund/composition/index.html`。

## 浮水印（防盜）

- 每支影片全程放「🍌 @banana.dailylife」：畫面正上方（y≈118px）、置中、40px、可可棕 60% 不透明。
- 做法照 `projects/kix-cash-tax-refund/composition/index.html` 的 `#watermark`。

## 畫面偏好

- 主題多是機場、退稅、出國流程：多用**流程圖（1→2→3）**、**時間軸**、**以前 vs 現在對照**。
- 常用圖示：✈️ 🧾 💴 💳 🛂 👶 🧳
- 親子感：適時放推車、小孩的小圖示，但不畫真人臉。
- 不放航空公司、機場、退稅業者的官方 logo。
