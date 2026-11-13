# 制度重整交付紀錄 2026-11-13

分支：`claude/weak-model-harness`；基準：`main@4e65fb8`。使用者授權把高階模型的判斷寫成較弱模型可以長期沿用的制度。本輪是本機修改、commit 與部署，不包含 push。改動前的 repo 檔案與部署副本備份在 `~/.ai-trash/ai-global-harness-backup-20261113-145610/`。

## 為什麼改

用 `setup/harness_stats.py` 掃描 20 個 session 的結果（完整數字見 [00-diagnosis.md](../../governance/00-diagnosis.md)）：

- 主模型越弱越不派工：Fable 約 13%、Opus 約 5%、Sonnet 不到 1%。主對話自己用 Bash 讀檔約 2,500 次、跑測試約 1,170 次、讀圖 585 張。
- 4 個 session 的 context 超過 90 萬 token，單一 session 最多壓縮 22 次。
- 授權與完成判準的責任檔在 20 個 session 中沒被讀過一次；只有 5 個 session 開過任何制度檔。
- 派工只有四成寫了驗收條件；內建 agent 被指定成 opus 243 次，與規則相反。

結論：舊制度的規則大多放在「需要時才讀」的檔案，實際上沒有被讀；規則本身偏向「依判斷」，較弱的模型無法執行。

## 改了什麼

| 交付項 | 檔案 | 行為差異 |
|---|---|---|
| A 診斷 | `governance/00-diagnosis.md`（新） | 三大病灶各附量測數字與修法；寫明制度補不了的洞 |
| B 全域入口 | `claude/CLAUDE.md`（重寫） | 每個任務都要用的規則改為內嵌：固定五步流程、派工觸發表、提問判準、session 交接。先分辨「主對話或 subagent」。路由改成「做某事之前先讀某檔」 |
| C 調度守則 | `governance/10-dispatch.md`（重寫） | 數字門檻的觸發表；模型與 effort 對照表；回報合約；每件事最多三次嘗試的升降級路徑；依風險分級的 fresh-context 驗收 |
| D 判斷準則 | `governance/25-rubrics.md`（新） | 九條 rubric：升級、完成、該不該問、換方法、品質底線、證據等級、模糊與品味題、範圍、交接；每條有正例與反例 |
| E 派工模板 | `governance/30-templates.md`（重寫） | 八份填空模板，每份標明 Agent 參數、驗收條件、回報格式 |
| F 維護協議 | `governance/40-maintenance.md`（增補）、`governance/45-lessons.md`（新） | 制度維護的固定順序；變更分 A 直接改、B1 派驗收、B2 加第二意見、C 先問；教訓回寫的條件、位置、格式、畢業與精簡門檻 |
| G 給未來的信 | `governance/90-letter.md`（新） | 三件最重要的事、八種退化方式與預防、未完成交接 |
| 角色 | `claude/agents/verifier.md`（新）、其餘五個角色各加一行 | 新增全域驗收角色；所有角色加上回報合約與「不再往下派工」 |
| 量測 | `setup/harness_stats.py`、`setup/test_harness_stats.py`（新） | 唯讀統計腳本與 5 個單元測試；`/ai-global stats` 入口 |
| 連動 | `governance/20-judgment.md`、`60`、`70`、`README.md`、`USER-GUIDE.md`、`codex/AGENTS.md`、`setup/govcheck.py`、`docs/reference/agent-runtime.md`、`docs/CHANGELOG.md`、根 `README.md`、`claude/skills/ai-global/SKILL.md` | 20 的中風險改為 fresh-context 驗收；記憶寫入改為引用 40；govcheck 的必要制度檔由 8 份增為 12 份、router 預算由 60 調為 80 行；Codex 入口只加新檔路由 |

## 與先前決策不同的地方

- 2026-09-06 移除的固定派工門檻，這次恢復。理由是上面的量測；之後要放寬屬於 C 級變更，需附數字。
- 2026-09-06 取消的教訓自動回寫，這次改為有條件回寫：三個條件都成立才記；制度檔本身仍然只在制度維護 session 修改。
- 2026-10-29 的「角色 agent 派工時不另傳 model」保留；內建 agent 改為必須顯式傳 `model` 與 `effort`，因為 `Explore` 沒傳時會沿用主對話模型。
- 角色 agent 的 `model` 與 `effort` 沒有更動。新增的 `verifier` 採 opus／low，與既有審查角色一致。

## 驗證

驗證結果在收尾時填入本節，見檔案末尾「收尾驗證」。

## 限制

- 沒有模型行為實測。新規則是否改變模型行為，尚無證據；`harness_stats.py` 是間接統計，不是對照實驗。
- 文字規則沒有強制力。建議的 `Agent` 派工檢查 hook 沒有實作，見 [90-letter.md](../../governance/90-letter.md)。
- 模型優先序、subagent 載入行為等平台事實，由 subagent 查閱官方文件摘要取得，沒有逐字核對原文。
- 外部第二意見的 `codex exec` 參數只用 `--help` 確認存在，沒有實跑。
- 沒有 Windows 與另一台機器的驗證；沒有 push。
- 本機 `~/.claude/settings.json` 沒有更動。
