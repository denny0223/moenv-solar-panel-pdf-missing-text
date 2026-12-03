# Evince 與環境部光電板簡報第 27 頁

這個實驗追查一張缺字的簡報截圖。官方 PDF 第 27 頁中，「浸泡情境下模擬溶出結果」、單位及中央兩個表頭是 PDF 文字，月份與數值在一張點陣圖裡。討論圖中前一組內容消失，表身和紅章仍然可見。貼文回覆提到「GNOME Evince 42.3 ?」；發行版、安裝方式及產圖操作仍待確認。

[查看最近一次 CI 的 RESULTS.md](RESULTS.md) · [歷次 GitHub Actions](https://github.com/denny0223/evince-page27-repro/actions/workflows/verify.yml) · [環境部官方 PDF](https://service.moenv.gov.tw/File/Get/moenv/zh-tw/A5GvquN2o227mX8) · [討論回覆](https://www.threads.com/@finjon_kiang/post/Dge-lIPktM3) · [對照截圖](https://www.threads.com/@wuzhaofu1031/post/Dgb969mGPaW/media)

## 最短的外觀重現方法

在裝有 Poppler 工具的 Linux 上，將官方原檔命名為 `source.pdf`。以下指令轉出第 27 頁的 HTML，並保留同一目錄的背景圖。

```sh
pdftohtml -c -f 27 -l 27 source.pdf slide.html
```

開啟 `slide-27.html` 能看到由瀏覽器疊上的標題與表頭。單獨開啟 `slide027.png`，紅框、紅章、格線、月份及數值都在，標題、單位與中央兩個表頭一起消失。這條路徑可以直接比對兩種輸出。當事人是否用過 PDF 轉 HTML 或取出背景圖，仍待原始檔與操作紀錄確認。

原檔先畫表格圖片，再用兩個白色矩形蓋住圖片的舊表頭，最後疊上新的 PDF 文字。轉出的背景圖裡仍有白色矩形。要查原檔的繪圖順序，可執行 `mutool trace source.pdf 27`。若要和 1536 × 864 的整頁影像比對，可在上述 `pdftohtml` 指令加入 `-zoom 1.6`。

## 在本機重跑

Linux 需要 Bash、Docker、Python 3、curl、sha256sum 與系統 CA 憑證。在 repo 根目錄執行以下指令。

```sh
./run.sh jammy
./run.sh noble
python3 report.py results local-report
```

若希望重製整個 HTML 網頁的瀏覽器截圖，可使用裝有 Chrome 或 Chromium、繁體中文字型與 Pillow 的主機，執行 `python3 experiment/preview_html.py results/jammy/latest`，再重新產生報告。

每次執行下載相同官方 PDF，檢查 SHA-256，從 GitHub Release 下載已封存的 amd64 Ubuntu 測試映像，驗證壓縮檔 SHA-256 和 Docker 映像 ID，再以全新的使用者設定啟動 Evince。實驗容器執行時關閉網路。也能從本機讀入已下載的原檔。

```sh
./run.sh jammy /path/to/original.pdf results/jammy
```

輸入檔 SHA-256 為 `122b32a3c57ca4641a9c660ea484631dc6c048396dd70e9f71259d5fc7e1063d`。Ubuntu 基底、封存檔雜湊與映像 ID 列在 [cases.json](experiment/cases.json)。每次執行建立獨立的結果目錄，latest 指向本次執行。報告保留整頁、未裁切的 GUI 畫面與像素量測。

## 實驗比較哪些操作

| 操作 | 留存證據 |
|---|---|
| Evince 直接開第 27 頁 | X11 原始視窗、整頁、表頭局部圖 |
| 在 Evince 按 Ctrl+S 儲存副本、再以 Evince 開啟 | 副本與原檔的 SHA-256、重開的截圖、MuPDF 對相同副本的渲染 |
| 在 Evince 按 Ctrl+P，透過 GTK「Print to File」得到 PDF，再以 Evince 開啟 | GTK 對話框、輸出檔資訊、重開的截圖、MuPDF 對列印檔的渲染 |
| 在表身的數值上按右鍵，選「另存圖片」 | 另存圖片的尺寸、表頭，及與 PDF 內嵌點陣圖的逐像素比較 |
| 用 Poppler 轉出 HTML，同時檢查背景 PNG | HTML 定位文字、背景 PNG、在 Chromium 載入兩者的截圖 |
| 直接用 MuPDF 和 Poppler/Cairo 畫出官方原檔 | 原始整頁與獨立引擎對照 |

在 1440 × 900 的虛擬 X11 螢幕上，Openbox 管理真正的 Evince 視窗。程式以紅框的上下緣找出投影片，要求連續兩張穩定畫面，再量測標題、單位、兩個中央表頭。月份、表身、右側表頭和紅章用來確認頁面與位置。原始視窗和量測 JSON 可公開逐一檢查。影像校準使用正常頁、人工遮掉全部或單一目標的對照、全白錯誤畫面；這些人工對照僅用於測試判讀。

## 用完整的 Ubuntu 桌面交叉驗證

CI 另從官方 Ubuntu 22.04.5 Desktop Live ISO 直接啟動 QEMU。客體使用 ISO 內建的 GNOME 和 Evince。實驗把原 PDF 放入第二片唯讀光碟，從客體實際登入的桌面工作階段啟動 Evince 的第 27 頁簡報模式，再由 QEMU 擷取虛擬顯示卡畫面。報告記錄實際使用 X11 或 Wayland、套件版本、KVM 或 TCG。客體不連網。ISO 與 PDF 均檢查 SHA-256。

在 Ubuntu 主機安裝套件後即可重跑。第一次執行會下載約 4.4 GB 的 ISO，後續沿用快取。可使用 KVM 的 Linux 主機執行較快。

```sh
sudo apt-get install qemu-system-x86 xorriso python3-pil curl
/usr/bin/python3 vm/boot.py
python3 report.py results local-report
```

## 能判定的範圍

Ubuntu 22.04 是查驗 42.3 的候選環境，24.04 提供較新版本對照。容器能固定應用程式及相依套件，與宿主共用核心。完整桌面對照涵蓋上述 Ubuntu 現場版及其實際啟動的工作階段。其他發行版、Flatpak、Snap 或客製設定需另外驗證。實體顯示卡問題需要相應硬體。某個環境可以重現，只能證明該路徑足以產生現象。

提供新線索時，以原檔雜湊、Evince 的套件來源與完整版本、桌面與 X11／Wayland、從開檔到上傳圖片的步驟最有幫助。若保有當時另存的 PDF 或尚未經社群平台壓縮的輸出圖片，即可進一步定位缺字發生在哪一步。
