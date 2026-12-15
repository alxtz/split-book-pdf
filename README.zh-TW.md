# split-book-pdf

[English](README.md) | 繁體中文

一個把教科書 PDF 切成「一章一個檔案」的 Claude skill。

書的 PDF 書籤常常是錯的：早一頁、少一章，或根本沒有。所以 Claude 會先讀目錄頁，看每個切點前後的頁面，再給你一張切割表確認。確認後才由一支小腳本切檔，並檢查每一頁都在。

```
BOOK/BOOK-CH0.pdf   第 1 章之前的所有頁面
BOOK/BOOK-CH1.pdf   每章一個檔案
BOOK/BOOK-CHX.pdf   附錄、參考文獻、索引
```

## 安裝

完全不需要 `pip install`，PDF 函式庫已經包在 plugin 裡。依你使用 Claude 的地方選一種方式。

### 在 Claude app（claude.ai、桌面版）

1. 打開 **Customize > Plugins**（[claude.ai/customize/plugins](https://claude.ai/customize/plugins)）。
2. 選 **Add > Add marketplace**，輸入 `alxtz/split-book-pdf`（或 `https://github.com/alxtz/split-book-pdf`）。
3. 在清單裡找到 **split-book-pdf**，按 **Add**。

plugin 會存在你的帳號上，下次用同一個帳號登入 Claude Code 時也會自動出現（如果 session 已經開著，執行 `/reload-plugins`）。

你的帳號要開啟程式碼執行（code execution），因為 Claude 會跑一支小腳本。

### 在 Claude Code（終端機）

在 Claude Code 的 session 裡執行：

```
/plugin marketplace add alxtz/split-book-pdf
/plugin install split-book-pdf@split-book-pdf
```

或者不透過 plugin 系統，直接把 `skills/split-book-pdf` 資料夾複製到 `~/.claude/skills/`。

之後要更新到新版本，執行 `/plugin marketplace update split-book-pdf`。

## 需求：腳本在哪裡跑

Claude 自己的指令在哪裡跑，腳本就在哪裡跑，所以那裡需要 Python 3.9 以上：

| 你在哪裡用 Claude | 腳本在哪裡跑 | 你需要什麼 |
|---|---|---|
| Claude app（網頁、桌面版、手機） | Claude 的雲端環境 | 什麼都不用，那裡本來就有 Python。 |
| Claude Code | 你自己的電腦 | `python3` 3.9 以上（macOS 和大部分 Linux 本來就有；Windows 要先從 [python.org](https://www.python.org/downloads/) 裝一次 Python） |

你永遠不用自己跑這支腳本，Claude 會跑。

## 把書交給 Claude

- **Claude Code**：直接講檔案路徑，例如 `~/Downloads/book.pdf`。切好的章節會寫在它旁邊。
- **Claude 桌面版**：讓 Claude 存取放書的資料夾（用 **Add folder**，或在 Claude 要求存取時按允許）。Claude 會把書複製到它的工作環境切好，再把章節寫回那個資料夾。
- **瀏覽器裡的 claude.ai**：把 PDF 附加在訊息裡。切好的檔案會出現在對話中讓你下載。很大的書可能超過上傳限制，這時改用桌面版。

## 使用方式

用你自己的話說，或在訊息框輸入 `/split-book-pdf`：

- 「把 `~/Downloads/analysis.pdf` 按章節切開，代號叫 MRA。」
- 「這本掃描版的書沒有書籤，可以幫我切成章節嗎？」
- 「把這本教科書切開，但每個附錄各自一個檔案。」

Claude 會先給你看切割表，你同意後才會切。這時你也可以要求別的檔名或別的切法。

## 它會執行、讀取和寫入什麼

- 它只執行一支 Python 腳本：`skills/split-book-pdf/scripts/bookpdf.py`。它用到的 pypdf 函式庫以原始碼形式放在旁邊的 `vendor` 資料夾裡。
- 腳本在 Claude 執行指令的地方運作。它不連網、不傳送任何東西，也不保留任何資料。
- Claude 為了決定切點，會讀這本書的文字和部分頁面，所以這些內容會成為你和 Claude 對話的一部分。
- 它會建立一個放章節的新資料夾，並在暫存資料夾裡留下幾個小工作檔。它從不修改原本的 PDF，也從不覆寫已經存在的資料夾。

請只切你有權複製的書。

## 用範例試試看

這會產生一本小小的、書籤故意出錯的假書。正確的切點寫在腳本最上方。

```
python3 tests/make_sample_book.py sample.pdf
```

## 出問題時

- **「already exists; nothing written」**：已經有同名的資料夾，換一個名字。
- **「the PDF needs a password」或「AES encryption」**：先另存一份沒有加密的副本。
- **切點錯了**：告訴 Claude 正確的頁碼。原檔沒被動過，可以重新切到新資料夾。
- **找不到 Python**（只有 Claude Code 會遇到）：從 python.org 安裝後再試一次。
- **Claude 沒有用到這個 skill**：確認 plugin 在 **Customize > Plugins**（Claude Code 裡是 `/plugin`）是開啟的，或輸入 `/split-book-pdf` 自己選它。
- **加 marketplace 失敗**：確認輸入的是 `alxtz/split-book-pdf`，一字不差。如果你用的是 Team 或 Enterprise 方案，可能要由 Owner 開放「加入自己的 marketplace」。

問題和 bug 回報：https://github.com/alxtz/split-book-pdf/issues

## 授權

MIT。`vendor` 裡的套件有各自的授權，授權檔也放在那裡。
