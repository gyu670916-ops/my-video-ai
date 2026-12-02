# 給 AI 的說明

這個 repo 是做 IG／Reels 知識型短影音的工具包（免費版）。使用者大多不寫程式，請用繁體中文、白話回覆。

- 技能在 `.claude/skills/`。
- 使用者想做影片 → 用 reel-pipeline 技能。使用者上傳自己拍的實拍素材（開箱、導覽、民宿／房間介紹）→ 用 footage-reel 技能，照裡面「使用者要的標準」做。`brands/` 底下沒有正式品牌（只有 `_example-` 開頭的範例）→ 先用 brand-setup 技能。
- **每一步做完都停下來**，等使用者確認才往下。
- 畫面上的數字、研究都要有出處（`storyboard/sources.md`），守則在 `broll-video/references/compliance.md` 和 `brands/<品牌>/compliance.md`。
- 不要把任何金鑰（API key）寫進檔案或 commit。
- 做完一個段落就 commit，讓使用者在 GitHub 看得到；素材和成品不進 Git（見 `.gitignore`），要交給使用者的 mp4 用 `git add -f`。
- 剛建好環境、或渲染出錯時，先跑 `bash .claude/skills/broll-video/scripts/check-setup.sh` 看缺什麼。
- 這個免費版沒有包含：AI 聲音複製配音、剖面與 3D 動畫模組。使用者問到時，照實說明免費版沒有，並建議先用無聲模式或自己錄音。實拍素材剪輯用專案自己加的 footage-reel 技能（手動剪輯流程，不是原工具包的標準功能）。
- **推送到 GitHub 失敗（403、沒有寫入權限）**：用白話告訴使用者，這是 Claude 的 GitHub App 還沒有這個 repo 的權限，請他到 https://github.com/settings/installations → Claude 旁邊的 Configure → Repository access 加入這個 repo → Save，設定好跟你說一聲再推一次。在那之前照常繼續做，不要卡住。
