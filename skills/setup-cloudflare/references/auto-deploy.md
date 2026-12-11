# 步驟 10：自動部署路線比較與路線 A

> `SKILL.md` 步驟 10 要問使用者選哪條路線時讀本檔。兩條都可行、取捨不同，**不可並存**——
> 同時接會讓每次 push 觸發兩次部署、互相覆蓋。選了路線 B 改讀 `references/github-actions.md`。

## 給使用者看的比較

| | A. 後台 Connect（預設） | B. GitHub Actions |
|---|---|---|
| 使用者要做的 | 在後台授權 GitHub App（每個新站都要點一次） | 貼一次 `CLOUDFLARE_API_TOKEN` secret |
| agent 能代做的 | 連結授權由使用者；其後可代 push 並查核 | 除了貼 secret 以外全部 |
| 設定放哪 | 後台，改動都要進去點 | repo 裡的 yml，進版控、可 review |
| 能否部署前擋測試 | 能，建置指令先跑測試 | **能**（測試沒過就不上線） |
| 長期憑證 | 無 | 有一顆 API Token |

**沒有密碼管理器的人建議選 A**：B 的 token 只會完整顯示一次，沒存下來的話，
下一個 repo 要再用就得重產一顆。（但已經設好的 B 不必為此拆掉——token 存在
GitHub 的加密 secret store 裡，使用者不需要再看到它，只有「要用到第二個 repo」
才會需要重產。）

## 路線 A：後台 Connect

1. 🖐️ 使用者在後台 → 該 Worker → Settings → Build → Connect 連結 Git repo：
   build 指令填建置指令、deploy 指令用預設值、production branch 選主要分支。
2. 連接成功後，push 到 production branch 會觸發 Cloudflare 建置與部署。
3. ⚠️ 發布時由 agent 在**使用者涵蓋本次發布的授權**後 push，核對建置結果與正式網址；
   同一批變更不要再執行本機 `wrangler deploy`。
