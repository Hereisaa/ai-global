# governance — AI 代理制度索引

> 外部參考路徑：本檔的 `../` 連結以 ai-global clone 的 `governance/` 為基準；部署副本請先從 `~/.ai-global/.deploy-state.json` 取得 `source_repo` 再解析。只在任務需要時讀取，不遞迴載入。

跨 Claude Code、Codex 共用的工作制度。兩側入口為 [Claude router](../claude/CLAUDE.md) 與 [Codex router](../codex/AGENTS.md)；部署方式見 [倉庫 README](../README.md)。此頁只提供索引，規則以各責任檔為準。

## 按需閱讀

| 文件 | 職責與讀取時機 |
|---|---|
| [00-diagnosis.md](00-diagnosis.md) | 這套制度在防什麼：三大病灶、量測數字與制度補不了的洞 |
| [10-dispatch.md](10-dispatch.md) | 派工觸發表、模型設定（一律 opus／high）、回報合約、重試路徑、誰來驗收 |
| [20-judgment.md](20-judgment.md) | 授權、風險、完成與驗收標準的唯一責任檔 |
| [25-rubrics.md](25-rubrics.md) | 拿不準時的逐條判準：失敗後重試、完成、該不該問、換方法、品質底線、交接，各附正反例 |
| [30-templates.md](30-templates.md) | 八份填空派工模板，含 Agent 參數、驗收條件與回報格式 |
| [40-maintenance.md](40-maintenance.md) | 修改制度的變更分級、檢查、部署、教訓回寫與量測 |
| [45-lessons.md](45-lessons.md) | 教訓收件匣：還沒畢業成規則的踩坑紀錄 |
| [50-safety.md](50-safety.md) | 安全規範的唯一責任檔 |
| [60-project-bootstrap.md](60-project-bootstrap.md) | 新專案配置、CI 與文件存放命名 |
| [70-behavior-contract.md](70-behavior-contract.md) | 工作與溝通方式；需要契約細節時讀取 |
| [80-engineering.md](80-engineering.md) | 工程設計、程式碼變更與交付格式 |
| [90-letter.md](90-letter.md) | 給未來 session 的信：最重要的三件事、退化方式與未完成交接 |
| [USER-GUIDE.md](USER-GUIDE.md) | 給使用者的日常操作、驗證與狀態判讀 |
| [agent-runtime.md](../docs/reference/agent-runtime.md) | 官方工具載入與權限機制、平台維護參考 |

歷史版本一律查 Git（`git log -p governance/`），不在 repo 內另存快照；舊規則與實測狀態不代表現行制度。

## 變更紀錄
- 2026-07-03 建檔（Fable 5）
- 2026-07-05 新增 60-project-bootstrap.md 並掛上兩側路由（Fable 5）
- 2026-07-05 新增 USER-GUIDE.md（使用者手冊）；環境強制層：gojiCI 檔就緒、Stop hook 腳本就緒待掛載（Fable 5）
- 2026-07-08 新增 70-behavior-contract.md（行為契約，Fable 5 蒸餾）與 REPORT-fable5-vs-opus.md（差異分析報告），兩側路由同步掛載（Fable 5）
- 2026-08-16 新增 80-engineering.md；目錄精簡：00-diagnosis、90-letter、REPORT-fable5-vs-opus 歸檔至 `backups/archived-*`，相關引用已修（Fable 5，應使用者要求）
- 2026-09-06 精簡為職責索引；新增執行環境參考，明定備份只供歷史查考。
- 2026-09-14 外部參考按需從 source_repo 解析，避免部署端斷鏈與無關讀取（Codex，使用者授權）。
- 2026-09-14 移除 `backups/` 目錄，歷史改查 Git；新增 `/ai-global evolve`（Opus 5，使用者授權）
- 2026-09-15 標題去掉舊 repo 名 agent-governance（Fable 5.1，使用者授權）
- 2026-10-02 工作契約改為按需查閱，與兩工具入口一致。
- 2026-11-13 新增 00、25、45、90 四份制度檔並更新各檔職責說明（使用者授權）。
- 2026-12-01 10、25 的職責說明改為模型一律 opus／high、重試路徑（使用者指示）。
