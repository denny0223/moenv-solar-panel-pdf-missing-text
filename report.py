"""Build a self-contained Markdown report and public evidence from fresh run directories."""
import argparse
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
        lines += [f"[GitHub Actions 第 {run} 次執行](https://github.com/{repo}/actions/runs/{run}) · "
                  f"[實驗程式 {sha[:10]}](https://github.com/{repo}/tree/{sha})", ""]
    body = []
    tally = dict.fromkeys(RESULTS, 0)
    for series, distro in SERIES.items():
        source = args.input / series
        target = assets / series
        target.mkdir(exist_ok=True)
        for path in sorted(source.glob("*")):
            if path.suffix in {".txt", ".tsv", ".json", ".png", ".sha256"}:
                shutil.copy2(path, target / path.name)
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
        hashes = read_json(target / "hashes.json")
        if hashes.get("input") and hashes.get("copy"):
            equality = "逐位元相同" if hashes["input"] == hashes["copy"] else "位元內容有差異"
            body += ["", f"此次儲存的副本與輸入檔 {equality}。 " + link("hashes.json", "SHA-256")]
        body += ["", links([link("container.txt","映像與套件快照"), link("packages.tsv","完整套件版本"),
                            link("session.txt","顯示環境"), link("pdf-fonts.txt","原檔內嵌字型"),
                            link("operations.json","操作紀錄"), link("print-dialog.screen.png","列印對話框"),
                            link("calibration.json","判讀校準")]), ""]
        issues = {k:v for k,v in read_json(target / "operations.json").items() if v != "ok"}
        if issues:
            for name, issue in issues.items():
                detail = " ".join(str(issue).splitlines())[:200]
                body.append(f"- `{name}` 執行異常。{detail} " + link(name+".error.screen.png","當時畫面"))
            body.append("")
    lines += ["檢驗目標是主標題、單位與中央兩個表頭消失，同一頁的月份、右側表頭、表身和紅章仍清楚可見。", ""]
    lines += ["、".join(f"{label} {tally[key]} 項" for key, label in RESULTS.items() if tally[key]) + "。", ""]
    if tally["visible"] == len(SERIES) * len(ROWS):
        lines += ["兩個環境的三種 Evince 操作與獨立渲染對照皆可見目標文字。本輪未重現討論圖中的缺字。", ""]
    elif tally["candidate"]:
        lines += ["符合缺字特徵的項目需要以整頁、原始視窗和獨立引擎交叉檢視，再隔離操作與套件版本。", ""]
    else:
        lines += ["可判讀的組合列於下表。執行失敗與畫面未對準的項目仍待查證。", ""]
    lines += body + ["## 判讀範圍", "",
        "映像以 amd64 digest 固定，發行版套件取自固定日期的 Ubuntu 快照。桌面路徑為 X11／Xvfb 與 Openbox，解析度 1440 × 900。截圖需包含可定位的紅框，且連續兩張畫面穩定。每個標記都與官方原檔校準過的像素分布比對。", "",
        "本次檢驗涵蓋未編輯的官方 PDF、GTK 儲存副本與 GTK 檔案列印機輸出。當事人的發行版、套件來源、桌面、顯示卡、原始輸出檔及完整步驟仍待提供。", "",
        "[官方原檔](https://service.moenv.gov.tw/File/Get/moenv/zh-tw/A5GvquN2o227mX8) · "
        "[Threads 原始回覆](https://www.threads.com/@finjon_kiang/post/Dge-lIPktM3) · "
        "[討論對照圖](https://www.threads.com/@wuzhaofu1031/post/Dgb969mGPaW/media)", ""]
    (args.output / "RESULTS.md").write_text("\n".join(lines))


if __name__ == "__main__":
    main()
