# 幫 Claude Code 的開場上下文瘦身

[English](README.md)

還沒打字前 Claude Code 就載入的內容，我們試著縮小並量了前後差異。
一台電腦、一套設定、Claude Code 2.1.358、2026 年 12 月。你的數字會不同，請用 `/context` 自己量。

![動畫：開場上下文從 33.1k 降到 24.3k](assets/demo.zh.gif)

[▶ 看影片版（MP4）](assets/demo.zh.mp4)

## 到底屌在哪

- **還沒做事就先扣了。** 系統指令、工具定義、記憶、技能說明開場就載入，之後每次呼叫模型都帶著走。
- **最大一塊是單一功能。** 光 artifacts 就量到 8.8k，約占那次 33.1k 的四分之一，一個環境變數就能關。
- **什麼都沒解除安裝。** 打 `clw` artifacts 就回來，瘦身過的技能打 `/名稱` 照樣能用。
- **最直覺的招沒用。** 斷開沒用的連接器，實測省 0。要犧牲功能前先量。

```mermaid
flowchart LR
    A[啟動 Claude Code] --> B[載入系統提示、工具、<br/>記憶、技能]
    B --> C[每次呼叫模型<br/>整包加對話重讀一次]
    C -->|下一步| C
    C -->|/clear| B
```

## 實測結果

![三種做法的前後對照](assets/compare.zh.png)

| 做法 | 前 → 後 | 省下 | 代價 |
|---|---|---|---|
| 不常用技能改 `name-only`，記憶索引縮短 | 22.3k → 18.5k | **3.8k** | 那些技能沒有說明，自動觸發可能變差（未測） |
| 關閉 artifacts | 33.1k → 24.3k | **8.8k** | 該次對話不能發佈或更新 artifacts |
| 斷開沒用的連接器 | 23.2k → 23.2k | **0** | 白白少了功能 |

每一列是各自條件下的前後對照（非互動／互動模式不同），不同列的總數不能互比。
artifacts 那列只量了一次互動模式，差額中約 0.7k 是對話訊息，不是固定載入。

### 3.8k 是從哪裡省的

![各分類前後](assets/breakdown.zh.png)

技能少 3.6k、記憶檔少 1.0k。總數只少 3.8k，是因為第二次量測的對話訊息多了約 0.7k。

### 8.8k 累積一天是多少

![8.8k 乘上呼叫次數](assets/cumulative.zh.png)

這是乘法，不是實測。快取讀取費率較低，所以不能當成費用或額度。

### artifacts 為什麼這麼重

開著時，每次對話都會載入幾個發佈工具的完整說明（參數、限制、規則）、何時與如何發佈的總則，以及其他工具的名稱清單。各部分占多少我們沒有分開量。

## 自己量一次

1. 執行 `/context`，記下總數。
2. 離開，改用 `CLAUDE_CODE_DISABLE_ARTIFACT=1 claude` 啟動。
3. 再跑 `/context`。要用同一模式、同一資料夾、同一模型比。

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

## 你適合做嗎

| 你的情況 | 建議 |
|---|---|
| 很少用 Claude Code 發網頁 | 預設關掉 artifacts |
| 每天發儀表板或報告 | 保持開啟 |
| 裝了一堆很少用的技能 | 改 `name-only` |
| 靠某技能自動觸發 | 保留它的說明 |

要還原：刪掉那兩行別名，或把 `skillOverrides` 裡的項目拿掉。

圖片和影片由 [`assets/make.py`](assets/make.py) 產生。

## 追蹤有沒有燒得比較慢

[`tokens.py`](tokens.py) 讀 Claude Code 存在本機的對話檔（`~/.claude*/projects/`），列出每天用量。不呼叫模型，自己在終端機跑不花 token。

```sh
python3 tokens.py      # 最近 14 天
python3 tokens.py 30
```

| 欄位 | 意思 |
|---|---|
| `calls` | 模型呼叫次數 |
| `start` | 新對話第一次呼叫的上下文（中位數），看瘦身效果 |
| `avg/call` | 每次呼叫平均上下文，看對話拖多長 |
| `new M` | 非快取讀取的輸入（百萬） |
| `out M` | 輸出（百萬） |
| `in M` | 總輸入（百萬），也跟當天做多少事有關 |

這是 token 數，不是額度百分比。對話檔格式沒有公開保證，Claude Code 改版後可能要調整。

## 省最多的其實是這個

每次呼叫模型都會重讀整段對話。做完一件事就 `/clear`，通常比以上全部都有用。
