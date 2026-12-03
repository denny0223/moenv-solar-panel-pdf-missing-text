# Evince 與環境部光電板簡報第 27 頁

這個實驗追查一張缺字的簡報截圖。官方 PDF 第 27 頁中，「浸泡情境下模擬溶出結果」、單位及中央兩個表頭是 PDF 文字，月份與數值在一張點陣圖裡。討論圖中前一組內容消失，表身和紅章仍然可見。貼文回覆提到「GNOME Evince 42.3 ?」；發行版、安裝方式及產圖操作仍待確認。

[查看最近一次 CI 的 RESULTS.md](RESULTS.md) · [歷次 GitHub Actions](../../actions/workflows/verify.yml) · [環境部官方 PDF](https://service.moenv.gov.tw/File/Get/moenv/zh-tw/A5GvquN2o227mX8) · [討論回覆](https://www.threads.com/@finjon_kiang/post/Dge-lIPktM3) · [對照截圖](https://www.threads.com/@wuzhaofu1031/post/Dgb969mGPaW/media)

## 在本機重跑

Linux 需要 Bash、Docker（含 BuildKit）、Python 3、curl、sha256sum 與系統 CA 憑證。在 repo 根目錄執行以下指令。

```sh
./run.sh jammy
./run.sh noble
python3 report.py results local-report
```

每次執行下載相同官方 PDF，檢查 SHA-256，使用鎖定的 amd64 Ubuntu 映像與 APT 套件快照，再以全新的使用者設定啟動 Evince。實驗容器執行時關閉網路。也能從本機讀入已下載的原檔。

```sh
./run.sh jammy /path/to/original.pdf results/jammy
```

輸入檔 SHA-256 為 `122b32a3c57ca4641a9c660ea484631dc6c048396dd70e9f71259d5fc7e1063d`。映像與快照日期列在 [cases.json](experiment/cases.json)。請用空的輸出目錄或同一輪的結果產生報告。

## 實驗比較哪些操作

| 操作 | 留存證據 |
|---|---|
| Evince 直接開第 27 頁 | X11 原始視窗、整頁、表頭局部圖 |
| 在 Evince 按 Ctrl+S 儲存副本、再以 Evince 開啟 | 副本與原檔的 SHA-256、重開的截圖、MuPDF 對相同副本的渲染 |
| 在 Evince 按 Ctrl+P，透過 GTK「Print to File」得到 PDF，再以 Evince 開啟 | GTK 對話框、輸出檔資訊、重開的截圖、MuPDF 對列印檔的渲染 |
| 直接用 MuPDF 和 Poppler/Cairo 畫出官方原檔 | 原始整頁與獨立引擎對照 |

在 1440 × 900 的虛擬 X11 螢幕上，Openbox 管理真正的 Evince 視窗。程式以紅框的上下緣找出投影片，要求連續兩張穩定畫面，再量測標題、單位、兩個中央表頭。月份、表身、右側表頭和紅章用來確認頁面與位置。原始視窗和量測 JSON 可公開逐一檢查。影像校準使用正常頁、人工遮掉全部或單一目標的對照、全白錯誤畫面；這些人工對照僅用於測試判讀。

## 能判定的範圍

Ubuntu 22.04 是查驗 42.3 的候選環境，24.04 提供較新版本對照。容器能固定應用程式及相依套件，與宿主共用核心。若取得桌面工作階段、Wayland、特定套件來源等線索，或找到異常組合，適合再用有完整桌面的 QEMU 客體交叉驗證。實體顯示卡問題需要相應硬體。某個環境可以重現，只能證明該路徑足以產生現象。

提供新線索時，以原檔雜湊、Evince 的套件來源與完整版本、桌面與 X11／Wayland、從開檔到上傳圖片的步驟最有幫助。若保有當時另存的 PDF 或尚未經社群平台壓縮的輸出圖片，即可進一步定位缺字發生在哪一步。
