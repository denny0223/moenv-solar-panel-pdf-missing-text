# 接手第 27 頁重現實驗

本專案調查環境部光電板簡報第 27 頁在 Threads 一張圖片中為何缺字。江明宗於 2026-12-05 補充，他是在 Evince 對圖片按右鍵另存。現行官方 PDF 在兩個受測版本都匯出自帶表頭的表格點陣圖。Poppler 轉成 HTML 後被單獨取出的背景 PNG 則會重現討論圖的缺字特徵。對外說明使用繁體中文。[調查結論與脈絡](README.md) · [CI 結果](RESULTS.md) · [下載網址與檔案沿革](PROVENANCE.md)

## 怎麼理解證據

- Threads 主文提出對「另存新檔」的質疑。江明宗自述使用 Linux，對套件的原話是「GNOME Evince 42.3 ?」。引用時保留說話者與問號。Ubuntu 22.04 是實驗選定的候選環境。若要確認歷史事件，需要當時輸出的檔案或具體操作紀錄。[主文與附圖](https://www.threads.com/@wuzhaofu1031/post/Dgb721lGMCd) · [套件回覆](https://www.threads.com/@finjon_kiang/post/Dge-lIPktM3)
- [12 月 5 日回應](https://www.threads.com/@finjon_kiang/post/DgjMT0CEswj)提供了操作與陳情截圖。檢查網站時，保留頁面網址、附件網址、取得時間、伺服器回應與檔案雜湊。網頁 JSON-LD 的修改時間、PDF Info 和 XMP 的文件時間，以及 Internet Archive 的擷取時間，各自指向不同事件。[PROVENANCE.md](PROVENANCE.md) 記錄已找回的舊網址、歷史證據與尚缺的檔案。收到舊檔時，先計算雜湊，與現行檔分開保存，再比較第 27 頁的內嵌表格與完整頁面。
- 記下操作和取得的檔案。例如 `Ctrl+S` 產生 PDF 副本，`Ctrl+P` 產生列印 PDF，表格右鍵匯出的是內嵌圖片，`pdftohtml -c` 則同時產生排好文字的網頁與背景 PNG。用同一份原檔測這四條路徑，證據各不相同。
- 本案的缺字特徵是主標題、單位和中央兩個表頭一起消失，同時仍見月份、表身、右側表頭與紅章。`candidate` 只代表畫面符合這組特徵。辨識工具的 `partial` 與 `invalid_frame` 分別表示局部差異與畫面無法判讀，需打開原始截圖核對。報告中的 `missing` 與 `uncalibrated` 表示缺乏可用證據。
- 檢查正向案例時，將 `html.screen.png`、`slide027.png` 與 `html-text.json` 放在一起看。若兩個版本的 PNG 雜湊相同，能確認的是兩次轉檔結果相同。報告結論應附上對應的版本、操作與證據。

## 程式與資料放在哪裡

| 工作 | 從這裡開始 |
|---|---|
| 核對原檔與重跑發行版 | [experiment/cases.json](experiment/cases.json) 固定 PDF 雜湊、Release 下載位置、映像封存檔 SHA-256 與 Docker 映像 ID。[run.sh](run.sh) 載入映像並保留每次的 `results/<series>/run.*`。 |
| 重現 Evince 操作與轉檔 | [experiment/session.sh](experiment/session.sh) 啟動 X11，[experiment/desktop.py](experiment/desktop.py) 操作 GUI、渲染副本並校準判讀。[experiment/html_case.py](experiment/html_case.py) 檢查 Poppler 的 HTML 與 PNG，[experiment/preview_html.py](experiment/preview_html.py) 在主機的 Chromium 系瀏覽器擷取完整網頁。 |
| 調整截圖定位或判讀 | [experiment/capture.py](experiment/capture.py) 由紅框定位投影片並等待穩定畫面。[experiment/measure.py](experiment/measure.py) 定義觀測區域與判定，[experiment/reference.json](experiment/reference.json) 存放官方原檔的參考數值。 |
| 檢查完整桌面 | [vm/boot.py](vm/boot.py) 驗證桌面 ISO、啟動 QEMU 並擷取虛擬顯示卡畫面。[vm/guest.py](vm/guest.py) 記錄客體的工作階段與套件，並啟動 Evince。 |
| 修改報告或 CI | [report.py](report.py) 讀取實測輸出並產生 Markdown 及證據目錄。[verify.yml](.github/workflows/verify.yml) 執行測試與發布。[images.yml](.github/workflows/images.yml) 建置並封存新的測試映像。 |

## 驗證與發布

在 repo 根目錄重跑容器。若要納入 HTML 瀏覽器截圖或完整 QEMU 桌面，先執行 [README 的本機步驟](README.md#在本機重跑-ci-實驗)，最後再產生報告。只重跑單一環境時，本機報告會標出其餘環境缺少結果。

```sh
./run.sh jammy
./run.sh noble
python3 report.py results local-report
```

變更量測時，檢查 `calibration.json` 的四種對照（完整頁、全部目標遮白、單一目標遮白、全白），再核對真實 Evince 視窗與 Poppler 背景 PNG。診斷失敗時，從 `results/<series>/latest/operations.json`、`run.log` 與該操作的 `*.error.screen.png` 開始。QEMU 的套件與顯示環境記在 `results/vm/guest.json` 和 `host.json`。

`RESULTS.md` 與 `evidence/` 由 CI 產生。編輯報告敘述或欄位時改 [report.py](report.py)，先看 `local-report/RESULTS.md` 及其相對連結。Pull request 的 `page27-report` artifact 包含整份報告。`main` 的發布工作會將報告及當次證據一併寫回 repo。更新 README 開頭的實測結論時，連到能支持該說法的操作與輸出。

新增發行版時，比照現有案例封存完整映像，記錄封存檔 SHA-256 和映像 ID，再更新 `cases.json`、工作流程的矩陣及報告收集清單，以及 `report.py` 的發行版對照。若只新增一項操作，沿用原檔與既有對照，保留操作紀錄、整頁畫面和量測值，讓讀者能判斷差異在哪一步出現。
