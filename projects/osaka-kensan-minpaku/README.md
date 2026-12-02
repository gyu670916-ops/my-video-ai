# 大阪民宿開箱：健杉民泊（實拍剪輯）

> 這支是實拍影片剪輯，**不在工具包免費版的標準流程裡**，是用一般剪輯方法手動做的。

- `edl.json`：剪輯表（每段用哪支原始影片的第幾秒到第幾秒、字幕）。每段口播都用語音辨識重新確認過。
- `build-base.py`：剪接＋穩定＋調色 → `inputs/base.mp4`（不進 Git）
  `python3 build-base.py <原始 .mov 資料夾>`
- `composition/`：字卡與三語字幕（Hyperframes）。日文字型 Noto Sans/Serif JP、Noto Serif TC 放在 `composition/fonts/`（不進 Git，從 Google Fonts 下載）。
- `output/osaka-kensan-minpaku-ig.mp4`：上傳用成品；`output/caption.txt`：說明文字
- `cover/reel-cover.png`：Reels 封面
