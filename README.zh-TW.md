# 幫 Claude Code 的開場上下文瘦身

[English](README.md)

還沒打字前 Claude Code 就載入的內容，我們試著縮小並量了前後差異。
一台電腦、一套設定、Claude Code 2.1.358、2026 年 12 月。你的數字會不同，請用 `/context` 自己量。

| 做法 | 前 → 後 | 省下 | 代價 |
|---|---|---|---|
| 不常用技能改 `name-only`，記憶索引縮短 | 22.3k → 18.5k | **3.8k** | 那些技能沒有說明，自動觸發可能變差（未測） |
| 關閉 artifacts | 33.1k → 24.3k | **8.8k** | 該次對話不能發佈或更新 artifacts |
| 斷開沒用的連接器 | 23.2k → 23.2k | **0** | 白白少了功能 |

每一列是各自條件下的前後對照（非互動／互動模式不同），不同列的總數不能互比。
artifacts 那列只量了一次互動模式，差額中約 0.7k 是對話訊息，不是固定載入。

## artifacts 平常關，要用時再開

加到 `~/.zshrc` 或 `~/.bashrc`：

```sh
alias claude='CLAUDE_CODE_DISABLE_ARTIFACT=1 claude'  # 平常用
alias clw='command claude'                            # 要做 artifacts 時用
```

對話中途不能切換：先離開，再打 `clw -c` 接回同一段對話。
不經過你 shell 別名啟動的 Claude Code，artifacts 仍是開著的。
這個變數在官方文件 [Disable artifacts](https://code.claude.com/docs/en/artifacts) 有記載。

## 技能只列名稱

在 `~/.claude/settings.json` 列出少用的技能：

```json
{
  "skillOverrides": {
    "pdf": "name-only",
    "xlsx": "name-only"
  }
}
```

仍可用 `/技能名` 執行。參考[技能文件](https://code.claude.com/docs/en/skills)。

## 省最多的其實是這個

每次呼叫模型都會重讀整段對話。做完一件事就 `/clear`，通常比以上全部都有用。
