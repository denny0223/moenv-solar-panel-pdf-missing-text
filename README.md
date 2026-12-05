# 環境部光電板簡報第 27 頁，為什麼在 Threads 上少了表頭？

**江明宗說他用 Evince 在表格上按右鍵「另存圖片」。用環境部現行 PDF 重做，確實會存出內嵌表格，但兩個表頭仍在，紅框和紅章都沒有。** Ubuntu 22.04（Evince 42.3）與 24.04（46.3.1）都得到同一組結果。討論圖的兩個表頭留白，卻保有紅框和紅章。[12 月 5 日回應及兩張附圖](https://www.threads.com/@finjon_kiang/post/DgjMT0CEswj) · [Evince 另存的表格](evidence/jammy/table-image.png)

**歷史快照證實，官網換過附件網址。** 舊網址現在會導向錯誤頁。2026 年 12 月 3 日 08:46 收到下載失敗陳情，同一專區的網頁記錄於 10:34 更新。現行 PDF 內記載的建立與修改時間都是 2025 年 10 月 17 日 15:21:36（台灣時間）。陳情前的 PDF 尚無可逐位元核對的副本，因此無法確定網站恢復下載時有沒有改過內容。[網址、時間、檔案雜湊與查證方法](PROVENANCE.md)

用 Poppler 將現行 PDF 轉成 HTML，再單獨開啟背景 PNG，可以重現討論圖的缺字特徵。這項實驗展示另一種可以產生相同畫面的方法。直接用 Evince 開啟、儲存 PDF 副本、列印成 PDF 或用 QEMU 啟動 Ubuntu 22.04.5 桌面開檔，文字都完整。[完整實驗結果](RESULTS.md)

[完整 CI 報告與並排截圖](RESULTS.md) · [Threads 討論串](https://www.threads.com/share/BrUZrRpiQJ) · [環境部原始 PDF 第 27 頁](https://service.moenv.gov.tw/File/Get/moenv/zh-tw/A5GvquN2o227mX8#page=27)

## 這串討論在問什麼

環境部在 2025 年 10 月 17 日的《光電板環境衝擊影響評估及因應》簡報中，列出了破碎光電板在不同液體浸泡一個月、三個月後的溶出結果。第 27 頁中央的兩個表頭分別是「浸泡試劑水（pH 6–7）」與「浸泡 TCLP 萃取液（pH 2.88，酸性）」。例如鉛（Pb）那一列的 **0.686 和 1.91 mg/L** 屬於酸性萃取液。少了表頭，讀者仍看得到數字，卻失去了判讀它們所需的實驗條件。[原始投影片](https://service.moenv.gov.tw/File/Get/moenv/zh-tw/A5GvquN2o227mX8#page=27) · [環境部對試驗條件的說明](https://enews.moenv.gov.tw/moenv-news/zh-tw/News/2107)

以下時間均為台灣時間。

1. **2026 年 12 月 2 日，吳山姆（@wuzhaofu1031）提出疑問。** 他質疑流傳圖片曾遭修改，在主文中轉述「另存新檔時誤刪」的說法，追問一般存檔如何只讓局部文字消失。主文附的是有表頭的圖。第二則的手機截圖中，上方「光電毒水比較可怕」配的是缺字圖，下方回覆貼出有表頭的版本。這兩張圖提供了可供複測的差異。[吳山姆主文](https://www.threads.com/@wuzhaofu1031/post/Dgb721lGMCd) · [第二則的對照圖](https://www.threads.com/@wuzhaofu1031/post/Dgb969mGPaW/media)
2. **同日，江明宗（@finjon_kiang）回覆他使用 Linux。** 環境部帳號也在主文下提供實驗資料專區。Denny Huang（@denny0223）接著詢問是哪個套件出現這個現象，希望能複測並回報上游。[江明宗的 Linux 回覆](https://www.threads.com/@finjon_kiang/post/Dgb_Fv1kqyT) · [環境部回覆](https://www.threads.com/@moenv.tw/post/DgcJXafkQ6O) · [第一次詢問套件](https://www.threads.com/@denny0223/post/DgcSYZSD43C)
3. **12 月 3 日 19:00，Denny 再次詢問套件。19:03，江明宗回覆「GNOME Evince 42.3 ?」。** 分享連結指向這則回覆。原文保留了問號，沒有給出發行版、套件來源或從開檔到產圖的步驟。因此本實驗選擇提供 Evince 42.3 的 Ubuntu 22.04 作為候選環境，並用 Ubuntu 24.04 對照。[Denny 的複測請求](https://www.threads.com/@denny0223/post/Dge-PCTGH86) · [江明宗的版本回覆](https://www.threads.com/@finjon_kiang/post/Dge-lIPktM3)
4. **12 月 4 日 01:37，Denny 公開測試檔的 SHA-256。12 月 5 日 10:20，江明宗補充操作。** 他說是在 Evince 對圖片按右鍵另存，當時取得的 PDF 已未保留，又表示現行下載是陳情後放回的。他附了下載失敗的陳情紀錄和選單畫面。前者畫面顯示案件處理中，後者可看到「另存影像為」選項。[Denny 公布雜湊的貼文](https://www.threads.com/@denny0223/post/DgfrvFBko-d) · [江明宗回應與附圖](https://www.threads.com/@finjon_kiang/post/DgjMT0CEswj)

## 為什麼白塊和數字會一起留下來

官方 PDF 先畫出一張自帶舊表頭的表格圖片，再用兩個白色矩形覆蓋舊表頭，最後疊上新的 PDF 文字。Poppler 的 `pdftohtml -c` 將白塊與表格畫進背景 PNG，把新表頭、主標題、單位和右下角頁碼 `27` 排在 HTML 裡。瀏覽器同時載入兩者時能看到完整內容。只取 PNG，就會看到白塊和下方數值。[內嵌表格的原表頭](evidence/jammy/table-image.crop.png) · [PDF 繪圖順序](evidence/jammy/page27.trace.xml) · [HTML 文字節點](evidence/jammy/html-text.json)

| CI 在瀏覽器開啟完整 HTML | CI 單獨開啟同一次轉檔的背景 PNG |
|---|---|
| ![完整 HTML 中可見主標題、單位、兩個表頭](evidence/jammy/html.crop.png) | ![背景 PNG 中兩個表頭留白，下方月份仍在](evidence/jammy/slide027.crop.png) |

## 怎麼重現

在有 Poppler 工具的 Linux 上，下載官方 PDF，確認 SHA-256，轉出第 27 頁。Ubuntu 的 `pdftohtml` 由 `poppler-utils` 提供。

```sh
curl -fL 'https://service.moenv.gov.tw/File/Get/moenv/zh-tw/A5GvquN2o227mX8' -o source.pdf
printf '%s  %s\n' '122b32a3c57ca4641a9c660ea484631dc6c048396dd70e9f71259d5fc7e1063d' 'source.pdf' | sha256sum -c -
pdftohtml -c -f 27 -l 27 source.pdf slide.html
```

在同一個目錄中分別開啟 `slide-27.html` 和 `slide027.png` 即可比對。若要輸出 1536 × 864 的背景圖，可在 `pdftohtml` 指令中加上 `-zoom 1.6`。若要直接檢查 PDF 的繪圖順序，可執行 `mutool trace source.pdf 27`。

## CI 如何驗證「另存新檔」的不同操作

| 操作 | 兩個 Ubuntu 容器的實測 |
|---|---|
| 用 Evince 開啟原檔 | 第 27 頁文字完整。用 Poppler/Cairo 與 MuPDF 獨立渲染也得到完整頁面。 |
| `Ctrl+S` 儲存 PDF 副本 | 副本的 SHA-256 與原檔相同。在 Evince 和 MuPDF 重開都能看到文字。 |
| `Ctrl+P` 用 GTK 列印成 PDF | 產生新的 PDF。在 Evince 和 MuPDF 重開都能看到文字，報告附有實際列印檔。 |
| 在表格數值上按右鍵「另存圖片」 | 得到 1527 × 611 的圖片，與 PDF 內嵌表格逐像素相同。舊表頭仍在，紅框和紅章都不在這張圖裡。 |
| `pdftohtml -c` 轉成網頁 | 完整 HTML 可見文字，單獨取背景 PNG 可見缺字特徵。 |

兩個容器的 Evince 與獨立引擎共 14 項整頁檢查。CI 在 X11／Xvfb 和 Openbox 中操作真正的 Evince。程式用紅框定位投影片，等待連續兩張穩定畫面，再量測標題、單位和兩個表頭。月份、表身、右側表頭與紅章用來確認截到了正確的頁面。每項判定都附有圖像和量測值。[檢視各項結果](RESULTS.md)

**QEMU 驗證完整桌面。** CI 從 Ubuntu 22.04.5 Desktop Live ISO 開機，把官方 PDF 放在另一片唯讀光碟，從客體 GNOME/X11 的 Evince 42.3 開啟第 27 頁，再從虛擬顯示卡擷取畫面。這涵蓋 ISO 隨附的 GNOME、Evince 與相依套件。Wayland、其他套件來源及實體顯示卡需要各自的觀測資料。[QEMU 原始畫面](evidence/vm/open.screen.png) · [客體桌面與套件版本](evidence/vm/guest.json) · [ISO 與加速方式](evidence/vm/host.json)

## 在本機重跑 CI 實驗

在有 Bash、Docker、Python 3、curl 與 `sha256sum` 的 Linux 主機執行以下指令。`run.sh` 會核對 PDF、已封存的 amd64 容器映像及其雜湊，再以全新使用者設定啟動已關閉網路的容器。每次執行都保留獨立目錄，`results/<代號>/latest` 指向本次結果。[映像版本與校驗值](experiment/cases.json)

```sh
./run.sh jammy
./run.sh noble
python3 report.py results local-report
```

打開 `local-report/RESULTS.md` 即可閱讀本機結果。已下載原檔時可用 `./run.sh jammy /path/to/source.pdf results/jammy`。若主機有 Chrome 或 Chromium、繁體中文字型及 Pillow，可先執行 `python3 experiment/preview_html.py results/jammy/latest`，再產生報告，納入完整 HTML 的瀏覽器截圖。

在 Ubuntu 主機加跑 QEMU 桌面，只需再執行下列指令。第一次會下載約 4.4 GB 的 ISO，之後沿用快取，可用 KVM 加速。

```sh
sudo apt-get install qemu-system-x86 xorriso python3-pil curl
/usr/bin/python3 vm/boot.py
python3 report.py results local-report
```

CI 在 pull request 提供報告與 artifacts，在 `main` 發布最新的 `RESULTS.md` 與 `evidence/`。若取得陳情前的 PDF 或上傳前的圖片，可將其雜湊、嵌入表格及整頁畫面與這份結果比對。[檔案來源調查](PROVENANCE.md) · [歷次 GitHub Actions](https://github.com/denny0223/moenv-solar-panel-pdf-missing-text/actions/workflows/verify.yml) · [維護與新增實驗](AGENTS.md)
