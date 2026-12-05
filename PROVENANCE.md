# 環境部光電板簡報換過下載網址，PDF 內容有沒有改過？

**舊官網的快照保存了另一個附件網址。2026 年 12 月 5 日複查時，舊網址導向錯誤頁，現行網址則能下載 33 頁 PDF。** 陳情收件到現行專區網頁更新相隔 1 小時 48 分 29 秒，時間順序支持下載問題曾被反映、頁面隨後更新。公開資料尚無法確認承辦人做了什麼，也無法確認更新前後 PDF 的內容是否相同。[陳情與操作截圖](https://www.threads.com/@finjon_kiang/post/DgjMT0CEswj) · [舊官網快照](https://web.archive.org/web/20260719001443/https://www.moenv.gov.tw/affairs/issues/solar-panel-cleanup/3681.html) · [現行官網](https://www.moenv.gov.tw/affairs/issues/solar-panel-cleanup-new/4050.html)

## 可以定位到哪些時間

以下使用台灣時間。Internet Archive 網址中的擷取時間為 UTC。

| 時間 | 紀錄 | 可以核對的事 |
|---|---|---|
| 2025-10-17 15:21:36 | 現行 PDF 的文件資訊與 XMP 都記載這個時間 | 檔內填寫的建立與修改時間相同。重新上傳既有檔案可以保留這些欄位。 |
| 2025-10-26、2026-03-16、2026-07-19 | 三次環境部舊專區快照中的「檔案下載PDF」都連到 `Hwt0qYFYr5sMV8L` | 可核對當時的附件網址。快照保存的是網頁。 [2025-10-26](https://web.archive.org/web/20251026114548/https://www.moenv.gov.tw/affairs/issues/solar-panel-cleanup/3681.html) · [2026-03-16](https://web.archive.org/web/20260316115154/https://www.moenv.gov.tw/affairs/issues/solar-panel-cleanup/3681.html) · [2026-07-19](https://web.archive.org/web/20260719001443/https://www.moenv.gov.tw/affairs/issues/solar-panel-cleanup/3681.html) |
| 2025-11-04 | 台灣事實查核中心指明簡報第 27 頁，並列出試劑水 pH 6–7 與酸性萃取液 pH 2.88 的四個鉛數值 | 兩種實驗條件在爭議前已可公開查到。文章引用的是線上翻頁版，未刊出原始 PDF 雜湊。[當時的報告](https://tfc-taiwan.org.tw/fact-check-reports/taiwan-epa-solar-panel-test-lead-levels-meet-water-quality-standards/) · [2025 年線上版快照](https://web.archive.org/web/20251126215349/https://issuu.com/cca-tw/docs/1141017_) |
| 2026-12-03 08:46:07 | 江明宗公開的陳情截圖顯示環境部收件，主旨為網頁附件無法下載，案件狀態為處理中 | 陳情內容指到現行專區的投影片下載連結，截圖未載處理結果。[回應第一張附圖](https://www.threads.com/@finjon_kiang/post/DgjMT0CEswj) |
| 2026-12-03 10:34:36 | 現行專區正文標註「檢視更新日期」為 115-12-03。該頁 JSON-LD 的 `NewsArticle.dateModified` 是 `2026-12-03T10:34:36.317+08:00` | 這是**介紹網頁**的更新。官網未在此列出哪個欄位變動或附件的上傳時間。[現行專區](https://www.moenv.gov.tw/affairs/issues/solar-panel-cleanup-new/4050.html) |
| 2026-12-04 01:37、12-05 10:40 | Denny 貼出複測檔的 SHA-256。隔日再次從現行網址實際 GET 到的檔案有相同雜湊 | 兩次記錄都晚於陳情，只能比對陳情後的檔案。[公開雜湊](https://www.threads.com/@denny0223/post/DgfrvFBko-d) · [官網 PDF](https://service.moenv.gov.tw/File/Get/moenv/zh-tw/A5GvquN2o227mX8) |

2026-12-05 查驗舊網址的第一個伺服器回應為 HTTP 302，指向 `/error`，接著回傳 HTML。現行網址回傳 HTTP 200 與 `application/pdf`。這次 PDF 的 HTTP 回應沒有 `Last-Modified` 或 `ETag`，`Date` 是此次 HTTP 回應的時間。以新、舊兩個附件網址分別查 Internet Archive 的 CDX 索引，當天都沒有找到可下載的歷史 PDF。可進一步判定內容是否換過的證據，是陳情前留存的 PDF、可信的檔案雜湊，或環境部能對應到附件的版本紀錄。[舊附件網址](https://service.moenv.gov.tw/File/Get/moenv/zh-tw/Hwt0qYFYr5sMV8L) · [舊附件封存查詢](https://web.archive.org/cdx/search/cdx?url=service.moenv.gov.tw%2FFile%2FGet%2Fmoenv%2Fzh-tw%2FHwt0qYFYr5sMV8L&output=json) · [現行附件封存查詢](https://web.archive.org/cdx/search/cdx?url=service.moenv.gov.tw%2FFile%2FGet%2Fmoenv%2Fzh-tw%2FA5GvquN2o227mX8&output=json)

## 現行 PDF 的識別資料

| 欄位 | 從檔案讀出的值 |
|---|---|
| 檔名、格式與大小 | `1141017光電板環境衝擊影響評估及因應.pdf`，PDF 1.7，33 頁，6,290,158 bytes |
| SHA-256 | `122b32a3c57ca4641a9c660ea484631dc6c048396dd70e9f71259d5fc7e1063d` |
| Info 的 CreationDate、ModDate | `D:20251017152136+08'00'` |
| XMP 的 CreateDate、ModifyDate | `2025-10-17T15:21:36+08:00` |
| Creator、Producer | `Microsoft® PowerPoint® LTSC` |
| XMP DocumentID、InstanceID | `uuid:FF7CD8A9-5B3B-4AE7-BDDD-B0316EA4B2AC` |

檔案末尾可以找到兩個交叉參照結尾。最後追加的內容只有交叉參照和 trailer。分別開啟第一個結尾和完整檔案，第 27 頁的渲染像素與內嵌表格像素均相同。這兩個結尾本身無法還原官網曾經提供的另一份 PDF。

## 右鍵另存的圖片

在現行 PDF 第 27 頁的表格數值上按右鍵另存，Evince 42.3 與 46.3.1 取出的都是 1527 × 611 的內嵌表格（PDF 物件 1284）。表頭分別寫著「浸泡試劑水」和「浸泡 TCLP 萃取液 B（pH 約 2.88）」。投影片另外疊上的新版表頭、紅框、紅章不在這張點陣圖內。流傳圖卻有紅框和紅章，兩個中央表頭留白。這讓我們可以排除使用**已驗雜湊的現行 PDF、直接另存這張表格**就得到該畫面的解釋。當事人表示初次操作的 PDF 已未保留。[另存圖原尺寸](evidence/jammy/table-image.png) · [逐像素比對](evidence/jammy/table-image.json) · [討論中的對照圖](https://www.threads.com/@wuzhaofu1031/post/Dgb969mGPaW/media) · [當事人的說明](https://www.threads.com/@finjon_kiang/post/DgjMT0CEswj)

## 自行複核

在有 curl 和 Poppler 工具的環境可以直接檢查下載、雜湊與 PDF 內部欄位。

```sh
curl -fLsS -D current.headers -o current.pdf 'https://service.moenv.gov.tw/File/Get/moenv/zh-tw/A5GvquN2o227mX8'
sha256sum current.pdf
pdfinfo -rawdates current.pdf
pdfinfo -meta current.pdf
pdfimages -f 27 -l 27 -list current.pdf
```

舊頁的附件連結可從 Internet Archive 保存的原始 HTML 讀出。現行介紹頁的 JSON-LD 含有發布和更新時間。網站日後再次更新時，時間也會改變。

```sh
curl -fsSL 'https://web.archive.org/web/20251026114548id_/https://www.moenv.gov.tw/affairs/issues/solar-panel-cleanup/3681.html' | grep -oE 'https://service\.moenv\.gov\.tw/File/Get/[^" ]+'
curl -fsSL 'https://www.moenv.gov.tw/affairs/issues/solar-panel-cleanup-new/4050.html' | grep -oE '"date(Published|Modified)":"[^"]+"'
```
