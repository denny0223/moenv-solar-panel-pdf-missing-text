# 第 27 頁顯示驗證結果

[GitHub Actions 執行紀錄](https://github.com/denny0223/moenv-solar-panel-pdf-missing-text/actions/runs/47469912658) · [實驗程式 2fddadab85](https://github.com/denny0223/moenv-solar-panel-pdf-missing-text/tree/2fddadab859408f9ff76ee1566dccda5b64324af)

檢驗目標是主標題、單位與中央兩個表頭消失，同一頁的月份、右側表頭、表身和紅章仍清楚可見。

江明宗說明他在表格上按右鍵「另存圖片」。用本次 PDF 重跑這一步，Ubuntu 22.04／Evince 42.3-0ubuntu3.2（1527 × 611）、Ubuntu 24.04／Evince 46.3.1-0ubuntu1.1（1527 × 611） 輸出的圖片都與內嵌表格逐像素相同。表格裡仍可讀到兩種浸泡液，流傳圖中可見的紅框和紅章位於表格圖片之外。下方各環境有另存出的圖片可供對照。[當事人操作說明](https://www.threads.com/@finjon_kiang/post/DgjMT0CEswj)

本次輸入檔的 [SHA-256](evidence/jammy/input.sha256)、[PDF 文件資訊](evidence/jammy/source-info.txt) 與 [XMP 原文](evidence/jammy/source-xmp.xml) 可交叉核對。網站何時換連結、是否換過檔案內容，另見[官網歷史版本調查](https://github.com/denny0223/moenv-solar-panel-pdf-missing-text/blob/main/PROVENANCE.md)。

Ubuntu 22.04（poppler-utils `22.02.0-2ubuntu0.15`）、Ubuntu 24.04（poppler-utils `24.02.0-1ubuntu9.11`） 可重現這個現象。**執行 `pdftohtml -c` 後，單獨開啟產出的背景 PNG，四處文字就會一起消失。** PDF 文字位於 HTML 的定位段落，背景保有格線、月份、數值與紅章。這組輸出證實一種可能的產圖途徑。當事人自述的操作是 Evince 右鍵另存圖片。

兩個版本產生的背景 PNG 逐位元相同，SHA-256 為 `4c08f17d101ef3ce300f572c5fc9bad7e4387b68e5126055a0938c1548fedaee`。

| 在瀏覽器開啟完整 HTML | 單獨開啟同份 HTML 使用的 PNG |
|---|---|
| ![完整 HTML 的表頭](evidence/jammy/html.crop.png) | ![單獨背景圖的表頭](evidence/jammy/slide027.crop.png) |

**為什麼兩個表頭會留白？** 官方 PDF 先畫出自帶表頭的點陣表格，在兩處舊表頭上畫白色矩形，再疊上新的 PDF 文字。HTML 的背景 PNG 保留白色矩形，新表頭和右下角頁碼 27 則寫在 HTML 的文字節點裡。 [內嵌表格的原表頭](evidence/jammy/table-image.crop.png) · [第 27 頁繪圖指令](evidence/jammy/page27.trace.xml) · [HTML 文字](evidence/jammy/html-text.json)

容器的 Evince 與獨立渲染對照共 14 項。文字完整 14 項。

QEMU 桌面檢查 1 項。文字完整。

在兩個容器環境中，直接開啟原檔、重開儲存的副本、重開列印產生的 PDF，三條 Evince 路徑都保留標題、單位與中央兩個表頭。

## Ubuntu 22.04

evince `42.3-0ubuntu3.2`、libpoppler-glib8 `22.02.0-2ubuntu0.15`、libcairo2 `1.16.0-5ubuntu2.1`、libfreetype6 `2.11.1+dfsg-1ubuntu0.4`、mupdf-tools `1.19.0+ds1-2`。

| 操作與讀取路徑 | 判定 | 證據 |
|---|---|---|
| 原檔 → Evince 視窗 | 文字完整 | [整頁](evidence/jammy/open.png) · [標題與表頭](evidence/jammy/open.crop.png) · [原始視窗](evidence/jammy/open.screen.png) · [像素量測](evidence/jammy/open.json) |
| Evince 儲存副本 → Evince 視窗 | 文字完整 | [整頁](evidence/jammy/copy.png) · [標題與表頭](evidence/jammy/copy.crop.png) · [原始視窗](evidence/jammy/copy.screen.png) · [像素量測](evidence/jammy/copy.json) |
| Evince／GTK 列印成 PDF → Evince 視窗 | 文字完整 | [整頁](evidence/jammy/print.png) · [標題與表頭](evidence/jammy/print.crop.png) · [原始視窗](evidence/jammy/print.screen.png) · [像素量測](evidence/jammy/print.json) |
| 原檔 → Poppler／Cairo | 文字完整 | [整頁](evidence/jammy/original-cairo.png) · [標題與表頭](evidence/jammy/original-cairo.crop.png) · [像素量測](evidence/jammy/original-cairo.json) |
| 原檔 → MuPDF | 文字完整 | [整頁](evidence/jammy/original-mupdf.png) · [標題與表頭](evidence/jammy/original-mupdf.crop.png) · [像素量測](evidence/jammy/original-mupdf.json) |
| Evince 副本 → MuPDF | 文字完整 | [整頁](evidence/jammy/copy-mupdf.png) · [標題與表頭](evidence/jammy/copy-mupdf.crop.png) · [像素量測](evidence/jammy/copy-mupdf.json) |
| Evince 列印 PDF → MuPDF | 文字完整 | [整頁](evidence/jammy/print-mupdf.png) · [標題與表頭](evidence/jammy/print-mupdf.crop.png) · [原始紙面](evidence/jammy/print-mupdf.paper.png) · [像素量測](evidence/jammy/print-mupdf.json) |

**Poppler 輸出 HTML。** 單獨開啟背景 PNG 符合四處缺字特徵。HTML 的文字節點保有四處原文。 [瀏覽器中的完整網頁](evidence/jammy/html.screen.png) · [單獨的背景圖](evidence/jammy/slide027.png) · [HTML 原始碼](evidence/jammy/slide-27.html) · [文字節點](evidence/jammy/html-text.json) · [背景像素量測](evidence/jammy/slide027.json) · [瀏覽器版本](evidence/jammy/browser.txt)

在表格數值上按右鍵，選擇「另存圖片」得到 1527 × 611 圖片，像素與 PDF 內嵌點陣圖完全相同。 [另存出的圖片](evidence/jammy/table-image.png) · [圖片中的原表頭](evidence/jammy/table-image.crop.png) · [逐像素比對](evidence/jammy/table-image.json) · [PDF 繪圖順序](evidence/jammy/page27.trace.xml)

此次儲存的副本與輸入檔逐位元相同。 [SHA-256](evidence/jammy/hashes.json) · [GTK 列印出的第 27 頁 PDF](evidence/jammy/printed-page27.pdf)

[封存映像與校驗值](evidence/jammy/container.txt) · [完整套件版本](evidence/jammy/packages.tsv) · [顯示環境](evidence/jammy/session.txt) · [原檔內嵌字型](evidence/jammy/pdf-fonts.txt) · [操作紀錄](evidence/jammy/operations.json) · [列印對話框](evidence/jammy/print-dialog.screen.png) · [判讀校準](evidence/jammy/calibration.json)

## Ubuntu 24.04

evince `46.3.1-0ubuntu1.1`、libpoppler-glib8t64 `24.02.0-1ubuntu9.11`、libcairo2 `1.18.0-3build1`、libfreetype6 `2.13.2+dfsg-1ubuntu0.2`、mupdf-tools `1.23.10+ds1-1build3`。

| 操作與讀取路徑 | 判定 | 證據 |
|---|---|---|
| 原檔 → Evince 視窗 | 文字完整 | [整頁](evidence/noble/open.png) · [標題與表頭](evidence/noble/open.crop.png) · [原始視窗](evidence/noble/open.screen.png) · [像素量測](evidence/noble/open.json) |
| Evince 儲存副本 → Evince 視窗 | 文字完整 | [整頁](evidence/noble/copy.png) · [標題與表頭](evidence/noble/copy.crop.png) · [原始視窗](evidence/noble/copy.screen.png) · [像素量測](evidence/noble/copy.json) |
| Evince／GTK 列印成 PDF → Evince 視窗 | 文字完整 | [整頁](evidence/noble/print.png) · [標題與表頭](evidence/noble/print.crop.png) · [原始視窗](evidence/noble/print.screen.png) · [像素量測](evidence/noble/print.json) |
| 原檔 → Poppler／Cairo | 文字完整 | [整頁](evidence/noble/original-cairo.png) · [標題與表頭](evidence/noble/original-cairo.crop.png) · [像素量測](evidence/noble/original-cairo.json) |
| 原檔 → MuPDF | 文字完整 | [整頁](evidence/noble/original-mupdf.png) · [標題與表頭](evidence/noble/original-mupdf.crop.png) · [像素量測](evidence/noble/original-mupdf.json) |
| Evince 副本 → MuPDF | 文字完整 | [整頁](evidence/noble/copy-mupdf.png) · [標題與表頭](evidence/noble/copy-mupdf.crop.png) · [像素量測](evidence/noble/copy-mupdf.json) |
| Evince 列印 PDF → MuPDF | 文字完整 | [整頁](evidence/noble/print-mupdf.png) · [標題與表頭](evidence/noble/print-mupdf.crop.png) · [原始紙面](evidence/noble/print-mupdf.paper.png) · [像素量測](evidence/noble/print-mupdf.json) |

**Poppler 輸出 HTML。** 單獨開啟背景 PNG 符合四處缺字特徵。HTML 的文字節點保有四處原文。 [瀏覽器中的完整網頁](evidence/noble/html.screen.png) · [單獨的背景圖](evidence/noble/slide027.png) · [HTML 原始碼](evidence/noble/slide-27.html) · [文字節點](evidence/noble/html-text.json) · [背景像素量測](evidence/noble/slide027.json) · [瀏覽器版本](evidence/noble/browser.txt)

在表格數值上按右鍵，選擇「另存圖片」得到 1527 × 611 圖片，像素與 PDF 內嵌點陣圖完全相同。 [另存出的圖片](evidence/noble/table-image.png) · [圖片中的原表頭](evidence/noble/table-image.crop.png) · [逐像素比對](evidence/noble/table-image.json) · [PDF 繪圖順序](evidence/noble/page27.trace.xml)

此次儲存的副本與輸入檔逐位元相同。 [SHA-256](evidence/noble/hashes.json) · [GTK 列印出的第 27 頁 PDF](evidence/noble/printed-page27.pdf)

[封存映像與校驗值](evidence/noble/container.txt) · [完整套件版本](evidence/noble/packages.tsv) · [顯示環境](evidence/noble/session.txt) · [原檔內嵌字型](evidence/noble/pdf-fonts.txt) · [操作紀錄](evidence/noble/operations.json) · [列印對話框](evidence/noble/print-dialog.screen.png) · [判讀校準](evidence/noble/calibration.json)

## Ubuntu 22.04.5 Desktop Live ISO／QEMU

客體桌面工作階段為 `x11`，GTK 使用 `x11`，Evince `42.3-0ubuntu3.1`、Poppler GLib `22.02.0-2ubuntu0.5`。 QEMU 使用 `kvm` 與 `virtio-vga (2D)`。

| 操作 | 判定 | 證據 |
|---|---|---|
| 以現場版桌面的 Evince 開啟原檔第 27 頁（簡報模式） | 文字完整 | [虛擬顯示卡原始畫面](evidence/vm/open.screen.png) · [整頁](evidence/vm/open.png) · [標題與表頭](evidence/vm/open.crop.png) · [客體套件與檔案雜湊](evidence/vm/guest.json) · [ISO 與 QEMU 版本](evidence/vm/host.json) · [像素量測](evidence/vm/open.json) |

## 判讀範圍

容器使用 SHA-256 與映像 ID 均固定的 amd64 Ubuntu 封存檔。容器的桌面路徑為 X11／Xvfb 與 Openbox，解析度 1440 × 900。截圖需包含可定位的紅框，且連續兩張畫面穩定。每個標記都與官方原檔校準過的像素分布比對。

本次檢驗涵蓋現行官方 PDF、Evince 右鍵另存圖片、GTK 儲存副本與 GTK 檔案列印機輸出。QEMU 從已核驗的 Ubuntu 桌面 ISO 啟動，透過虛擬顯示卡擷取畫面。能否將實驗結果歸因到當時的上傳，取決於當事人的 PDF 或上傳前圖片能否與測試樣本比對。

[官方原檔](https://service.moenv.gov.tw/File/Get/moenv/zh-tw/A5GvquN2o227mX8) · [Threads 原始回覆](https://www.threads.com/@finjon_kiang/post/Dge-lIPktM3) · [討論對照圖](https://www.threads.com/@wuzhaofu1031/post/Dgb969mGPaW/media)
