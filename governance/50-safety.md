# 50 — 安全細則

> 本檔定義代理操作工作環境的安全底線。任務授權判準見 [20-judgment.md](20-judgment.md)；已授權範圍內的正常改檔不需要每次重問。

## 可逆刪除

- 禁止用 `rm`、`rmdir` 或程式化刪除（例如 Python `os.remove`、Node `fs.unlink`）直接銷毀工作檔案；改用 `mv`／`Move-Item` 移到 `~/.ai-trash/`，加時間戳並避免覆蓋既有項目。
- 動作前確認精確目標、內容及是否有未提交資料。描述與現況有實質差異時，先釐清受影響的操作；可獨立完成的安全工作繼續。
- 每批建立獨立目的目錄，保留來源路徑資訊；同名檔分開存放，不能用時間戳掩蓋覆蓋風險。回報來源與新路徑，代理不主動清空 trash。

macOS／Linux 單檔範例（路徑須換成已核實目標）：

```bash
mkdir -p "$HOME/.ai-trash"
trash_batch=$(mktemp -d "$HOME/.ai-trash/cleanup-$(date +%Y%m%d-%H%M%S)-XXXXXX")
mv "src/old_button.tsx" "$trash_batch/old_button.tsx"
```

Windows 使用 `Move-Item`，同樣先建立唯一目的目錄並確認目的檔不存在，不使用 `-Force` 覆蓋備份。

既有例外維持限定範圍：工具原生清理指令產生的可重建暫存／建置產物（例如 `flutter clean`、node_modules、build、Pods、DerivedData），以及 `.DS_Store`／`Thumbs.db` 可清理；先證明目標是可重建產物且不含使用者資料，不能只憑目錄名稱套用例外。`git restore --staged <file>` 僅取消暫存，不是刪檔。

套用例外時的做法：優先執行該工具自己的清理指令（例如 `flutter clean`、專案定義的 clean 指令）。在掛了 guard-delete hook 或 permissions deny 的環境，直接的刪除指令即使符合例外也會被擋下；被擋時改用原生清理指令，或把目標 `mv` 到 `~/.ai-trash/`，不要換一種寫法再刪，那是繞過防護。

## 不可逆／對外操作

- force push（含 force-with-lease）、刪遠端分支、改寫已發布歷史、部署、套件發布、改公開狀態、一般 push，以及寄信／訊息／issue 或 PR 留言，都需使用者對這次具體操作的明確授權。
- 授權須能確定目標及範圍；已明確要求的同一操作不重複確認。過去相似任務的同意不代表這次或另一個目標也獲授權。
- 先完成可安全準備與驗證的工作，再為缺少授權的最後一步提供具體可審閱結果。不能為了測試而真的發布、刪資料或修改遠端。
- 編輯既有檔案不因「非本 session 建立」就一律重新確認。先讀現況、保留未提交工作；授權不足、會丟失資料或目標有實質歧義時才停下該操作。

## 憑證與秘密

- 真實 `.env`／環境設定、auth.json、金鑰、token 與憑證：不貼回覆、不 commit、不傳外部服務、不寫入 log 或 repo 內備份。需要引用時只用變數名。
- `.env.example` 只可包含變數名、空值或明顯假值；確認沒有真實秘密後才可追蹤。檔名是 example 不代表內容自動安全。
- 設定查核只讀所需欄位，輸出允許公開的設定名稱與檢查結果；不要把完整設定、錯誤行或秘密值印出來。
- 重要檔案改動前需可回復；Git 基準與安全備份流程統一依 [40-maintenance.md](40-maintenance.md)。

## 執行層與驗證邊界

- Markdown 是行為約定，不是安全隔離。sandbox／工具權限限制可操作範圍；執行前 command hook 可攔已定義操作（Claude Code 的 `~/.claude/hooks/guard-delete.sh` 擋整條指令中的 rm／rmdir／find -delete／Remove-Item／git clean -f，permissions deny 只比對前綴）；CI 驗證提交結果。各層能力不同，不能互相冒充；hook 有沒有掛在 settings.json 要另外查證。
- shell 黑名單無法全面攔住 Python、其他工具或網路傳輸；不要用加幾個命令樣式宣稱所有紅線已受強制。
- 新增防護需涵蓋允許與拒絕案例，使用 mock／隔離測試，確認 hook 實際掛載。執行後 hook 不能撤銷已發生的外部動作。
- 未驗證的平台、未掛載的防護與無權限控制的環境，明確標為未驗證或限制；不自行切換全域權限設定。

## 變更紀錄
- 2026-07-03 建檔（Fable 5）
- 2026-09-07 保留可逆刪除與保密底線，釐清本次授權、既有檔案修改與無秘密範本，補上工具保護的實際邊界。
- 2026-09-07 合併至 main 時 trash 路徑改為 `~/.ai-trash/`（兩平台同路徑，不再依賴 `~/Developer`）（Fable 5.1）
- 2026-09-15 補記 guard-delete hook 為執行前攔截層，掛載狀態須另行查證（Fable 5.1，使用者授權）
- 2026-11-13 補充例外的實際做法：優先用原生清理指令；被防護擋下時改用原生指令或搬到 trash，不換寫法再刪（使用者授權；例外範圍本身沒有改變）。
