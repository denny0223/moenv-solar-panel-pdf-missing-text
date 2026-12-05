"""Build a self-contained Markdown report and public evidence from fresh run directories."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil

ROWS = {
    "open": "原檔 → Evince 視窗",
    "copy": "Evince 儲存副本 → Evince 視窗",
    "print": "Evince／GTK 列印成 PDF → Evince 視窗",
    "original-cairo": "原檔 → Poppler／Cairo",
    "original-mupdf": "原檔 → MuPDF",
    "copy-mupdf": "Evince 副本 → MuPDF",
    "print-mupdf": "Evince 列印 PDF → MuPDF",
}
RESULTS = {"visible":"文字完整", "candidate":"符合缺字特徵，待人工核對",
           "partial":"局部差異，待人工核對", "invalid_frame":"畫面無法判讀",
           "missing":"未取得結果", "uncalibrated":"校準失敗，待檢查"}
SERIES = {"jammy":"Ubuntu 22.04", "noble":"Ubuntu 24.04"}


def read_json(path):
    return json.loads(path.read_text()) if path.exists() else {}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    assets = args.output / "evidence"
    assets.mkdir(exist_ok=True)
    lines = ["# 第 27 頁顯示驗證結果", ""]
    if os.getenv("GITHUB_RUN_ID"):
        repo = os.environ["GITHUB_REPOSITORY"]
        run = os.environ["GITHUB_RUN_ID"]
        sha = os.environ["GITHUB_SHA"]
        lines += [f"[GitHub Actions 執行紀錄](https://github.com/{repo}/actions/runs/{run}) · "
                  f"[實驗程式 {sha[:10]}](https://github.com/{repo}/tree/{sha})", ""]
    body = []
    tally = dict.fromkeys(RESULTS, 0)
    html_cases = []
    image_exports = []
    for series, distro in SERIES.items():
        source = args.input / series
        if (source / "latest").is_dir():
            source = source / "latest"
        target = assets / series
        target.mkdir(exist_ok=True)
        for path in sorted(source.glob("*")):
            if path.suffix in {".txt", ".tsv", ".json", ".png", ".sha256"} or path.name in {"slide-27.html", "printed-page27.pdf", "page27.trace.xml", "source-xmp.xml"}:
                shutil.copy2(path, target / path.name)
        if not any(target.iterdir()):
            (target / "status.txt").write_text("本次工作未取得輸出，詳見 CI 紀錄。\n")
        versions = {}
        package_file = target / "packages.tsv"
        if package_file.exists():
            for line in package_file.read_text().splitlines():
                name, _, version = line.partition("\t")
                versions[name.split(":")[0]] = version
        body += [f"## {distro}", ""]
        stack = [f"{p} `{versions[p]}`" for p in ["evince", "libpoppler-glib8",
                 "libpoppler-glib8t64", "libcairo2", "libfreetype6", "mupdf-tools"] if p in versions]
        if stack:
            body += ["、".join(stack) + "。", ""]
        rel = "evidence/" + series + "/"
        def link(file, label):
            return f"[{label}]({rel}{file})" if (target / file).exists() else ""
        def links(items):
            return " · ".join(v for v in items if v) or "—"
        calibrated = read_json(target / "calibration.json") == {
            "visible":"visible", "candidate":"candidate", "partial":"partial", "invalid_frame":"invalid_frame"}
        body += ["| 操作與讀取路徑 | 判定 | 證據 |",
                 "|---|---|---|"]
        for key, desc in ROWS.items():
            result = read_json(target / (key + ".json")).get("result", "missing")
            if result != "missing" and not calibrated:
                result = "uncalibrated"
            tally[result] += 1
            evidence = links([link(key+".png", "整頁"), link(key+".crop.png", "標題與表頭"),
                              link(key+".screen.png", "原始視窗"), link(key+".paper.png", "原始紙面"),
                              link(key+".json", "像素量測")])
            body.append(f"| {desc} | {RESULTS[result]} | {evidence} |")
        html_data = read_json(target / "html-text.json")
        html_image = read_json(target / "slide027.json").get("result")
        confirmed = (calibrated and html_image == "candidate" and
                     len(html_data.get("contains", {})) == 4 and all(html_data["contains"].values()))
        if html_data:
            if confirmed:
                html_cases.append((series, distro, versions.get("poppler-utils", "?")))
            body += ["", "**Poppler 輸出 HTML。** "
                + ("單獨開啟背景 PNG 符合四處缺字特徵。HTML 的文字節點保有四處原文。 " if confirmed
                   else "此環境的背景圖與 HTML 文字狀態請參見量測。 ")
                + links([link("html.screen.png","瀏覽器中的完整網頁"),link("slide027.png","單獨的背景圖"),
                         link("slide-27.html","HTML 原始碼"),link("html-text.json","文字節點"),
                         link("slide027.json","背景像素量測"),link("browser.txt","瀏覽器版本")])]
        table = read_json(target / "table-image.json")
        if table:
            w, h = table["size"]
            same = "像素與 PDF 內嵌點陣圖完全相同" if table["matches_embedded_pixels"] else "像素有差異"
            if table["matches_embedded_pixels"]:
                image_exports.append(f"{distro}／Evince {versions.get('evince', '?')}（{w} × {h}）")
            body += ["", f"在表格數值上按右鍵，選擇「另存圖片」得到 {w} × {h} 圖片，{same}。 "
                     + links([link("table-image.png","另存出的圖片"),link("table-image.crop.png","圖片中的原表頭"),
                              link("table-image.json","逐像素比對"),link("page27.trace.xml","PDF 繪圖順序")])]
        hashes = read_json(target / "hashes.json")
        if hashes.get("input") and hashes.get("copy"):
            equality = "逐位元相同" if hashes["input"] == hashes["copy"] else "位元內容有差異"
            body += ["", f"此次儲存的副本與輸入檔{equality}。 " + links([link("hashes.json", "SHA-256"),
                     link("printed-page27.pdf", "GTK 列印出的第 27 頁 PDF")])]
        body += ["", links([link("container.txt","封存映像與校驗值"), link("packages.tsv","完整套件版本"),
                            link("session.txt","顯示環境"), link("pdf-fonts.txt","原檔內嵌字型"),
                            link("operations.json","操作紀錄"), link("print-dialog.screen.png","列印對話框"),
                            link("calibration.json","判讀校準")]), ""]
        issues = {k:v for k,v in read_json(target / "operations.json").items() if v != "ok"}
        if issues:
            for name, issue in issues.items():
                detail = " ".join(str(issue).splitlines())[:200]
                body.append(f"- `{name}` 執行異常。{detail} " + link(name+".error.screen.png","當時畫面"))
            body.append("")
    vm = args.input / "vm"
    vm_dir = assets / "vm"
    vm_dir.mkdir(exist_ok=True)
    for file in vm.glob("*"):
        if file.is_file() and file.suffix in {".png", ".json", ".txt", ".log"}:
            shutil.copy2(file, vm_dir / file.name)
    guest = read_json(vm / "guest.json")
    host = read_json(vm / "host.json")
    point = read_json(vm / "open.json").get("result", "missing")
    body += ["## Ubuntu 22.04.5 Desktop Live ISO／QEMU", ""]
    if guest:
        packages = guest.get("packages", {})
        body += [f"客體桌面工作階段為 `{guest.get('session')}`，GTK 使用 `{guest.get('gdk')}`，"
                 f"Evince `{packages.get('evince')}`、Poppler GLib `{packages.get('libpoppler-glib8')}`。"
                 f" QEMU 使用 `{host.get('accelerator')}` 與 `{host.get('video')}`。", ""]
    vm_links = " · ".join(f"[{label}](evidence/vm/{file})" for file,label in
                         [("open.screen.png","虛擬顯示卡原始畫面"),("open.png","整頁"),
                          ("open.crop.png","標題與表頭"),("guest.json","客體套件與檔案雜湊"),
                          ("host.json","ISO 與 QEMU 版本"),("open.json","像素量測"),
                          ("serial.txt","啟動紀錄")] if (vm_dir/file).exists())
    body += ["| 操作 | 判定 | 證據 |", "|---|---|---|",
             f"| 以現場版桌面的 Evince 開啟原檔第 27 頁（簡報模式） | {RESULTS[point]} | {vm_links or '—'} |", ""]
    lines += ["檢驗目標是主標題、單位與中央兩個表頭消失，同一頁的月份、右側表頭、表身和紅章仍清楚可見。", ""]
    if image_exports:
        lines += ["江明宗說明他在表格上按右鍵「另存圖片」。用本次 PDF 重跑這一步，"
                  + "、".join(image_exports) + " 輸出的圖片都與內嵌表格逐像素相同。"
                  "表格裡仍可讀到兩種浸泡液，流傳圖中可見的紅框和紅章位於表格圖片之外。"
                  "下方各環境有另存出的圖片可供對照。[當事人操作說明](https://www.threads.com/@finjon_kiang/post/DgjMT0CEswj)", ""]
    for series in SERIES:
        source_dir = assets / series
        if all((source_dir / name).is_file() for name in ("input.sha256", "source-info.txt", "source-xmp.xml")):
            lines += [f"本次輸入檔的 [SHA-256](evidence/{series}/input.sha256)、"
                      f"[PDF 文件資訊](evidence/{series}/source-info.txt) 與 [XMP 原文](evidence/{series}/source-xmp.xml) 可交叉核對。"
                      "網站何時換連結、是否換過檔案內容，另見"
                      "[官網歷史版本調查](https://github.com/denny0223/moenv-solar-panel-pdf-missing-text/blob/main/PROVENANCE.md)。", ""]
            break
    if html_cases:
        versions = "、".join(f"{distro}（poppler-utils `{v}`）" for _, distro, v in html_cases)
        ex = html_cases[0][0]
        lines += [f"{versions} 可重現這個現象。**執行 `pdftohtml -c` 後，單獨開啟產出的背景 PNG，四處文字就會一起消失。** "
                  "PDF 文字位於 HTML 的定位段落，背景保有格線、月份、數值與紅章。這組輸出證實一種可能的產圖途徑。"
                  "當事人自述的操作是 Evince 右鍵另存圖片。", ""]
        png_hashes = {hashlib.sha256((assets/s/"slide027.png").read_bytes()).hexdigest() for s, _, _ in html_cases}
        if len(html_cases) > 1 and len(png_hashes) == 1:
            lines += [f"兩個版本產生的背景 PNG 逐位元相同，SHA-256 為 `{next(iter(png_hashes))}`。", ""]
        if (assets/ex/"html.crop.png").exists():
            lines += ["| 在瀏覽器開啟完整 HTML | 單獨開啟同份 HTML 使用的 PNG |",
                      "|---|---|",
                      f"| ![完整 HTML 的表頭](evidence/{ex}/html.crop.png) | ![單獨背景圖的表頭](evidence/{ex}/slide027.crop.png) |", ""]
        source_image = read_json(assets/ex/"table-image.json")
        if source_image.get("matches_embedded_pixels") and (assets/ex/"page27.trace.xml").exists():
            lines += ["**為什麼兩個表頭會留白？** 官方 PDF 先畫出自帶表頭的點陣表格，在兩處舊表頭上畫白色矩形，再疊上新的 PDF 文字。"
                      "HTML 的背景 PNG 保留白色矩形，新表頭和右下角頁碼 27 則寫在 HTML 的文字節點裡。 "
                      f"[內嵌表格的原表頭](evidence/{ex}/table-image.crop.png) · [第 27 頁繪圖指令](evidence/{ex}/page27.trace.xml) · [HTML 文字](evidence/{ex}/html-text.json)", ""]
    lines += ["容器的 Evince 與獨立渲染對照共 14 項。"+"、".join(f"{label} {tally[key]} 項" for key, label in RESULTS.items() if tally[key]) + "。", ""]
    lines += [f"QEMU 桌面檢查 1 項。{RESULTS[point]}。", ""]
    if tally["visible"] == len(SERIES) * len(ROWS):
        lines += ["在兩個容器環境中，直接開啟原檔、重開儲存的副本、重開列印產生的 PDF，三條 Evince 路徑都保留標題、單位與中央兩個表頭。", ""]
    elif tally["candidate"]:
        lines += ["符合缺字特徵的項目需要以整頁、原始視窗和獨立引擎交叉檢視，再隔離操作與套件版本。", ""]
    else:
        lines += ["可判讀的組合列於下表。執行失敗與畫面未對準的項目仍待查證。", ""]
    lines += body + ["## 判讀範圍", "",
        "容器使用 SHA-256 與映像 ID 均固定的 amd64 Ubuntu 封存檔。容器的桌面路徑為 X11／Xvfb 與 Openbox，解析度 1440 × 900。截圖需包含可定位的紅框，且連續兩張畫面穩定。每個標記都與官方原檔校準過的像素分布比對。", "",
        "本次檢驗涵蓋現行官方 PDF、Evince 右鍵另存圖片、GTK 儲存副本與 GTK 檔案列印機輸出。QEMU 從已核驗的 Ubuntu 桌面 ISO 啟動，透過虛擬顯示卡擷取畫面。能否將實驗結果歸因到當時的上傳，取決於當事人的 PDF 或上傳前圖片能否與測試樣本比對。", "",
        "[官方原檔](https://service.moenv.gov.tw/File/Get/moenv/zh-tw/A5GvquN2o227mX8) · "
        "[Threads 原始回覆](https://www.threads.com/@finjon_kiang/post/Dge-lIPktM3) · "
        "[討論對照圖](https://www.threads.com/@wuzhaofu1031/post/Dgb969mGPaW/media)", ""]
    (args.output / "RESULTS.md").write_text("\n".join(lines))


if __name__ == "__main__":
    main()
