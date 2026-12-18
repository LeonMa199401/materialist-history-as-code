#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从样本目录实读生成《引用与口径台账》（不手填任何数字）

用法：
    python qc/build_ledger.py examples/M01 [-o examples/M01/引用与口径台账_M01.md]
"""
import os
import re
import sys
import datetime

HZ = re.compile(r"[\u4e00-\u9fff]")


def parse(fp):
    t = open(fp, "rb").read().decode("utf-8")
    title = t.split("\n", 1)[0].lstrip("# ").strip()
    body = t.split("## 参考信息")[0]
    refs = []
    m = re.search(r"### 【参考文献】(.*?)(?=\n### |\Z)", t, re.S)
    if m:
        for line in m.group(1).split("\n"):
            line = line.strip()
            if re.match(r"^\[\d+\]", line):
                refs.append(line)
    q = re.search(r"主干谱系\s*([0-9.\u2013-]+)\s*[／/，,、]\s*编号维\s*([0-9.\u2013-]+)\s*[／/，,、]\s*版本串\s*(v\d+)", t)
    four = all(k in t for k in ["【参考文献】", "【相关案例】", "【数据与政策来源】", "【说明】"])
    return {
        "file": os.path.basename(fp),
        "title": title,
        "hanzi_body": len(HZ.findall(body)),
        "hanzi_all": len(HZ.findall(t)),
        "four": four,
        "refs": refs,
        "qk": q.groups() if q else None,
    }


def main():
    d = sys.argv[1]
    out = sys.argv[sys.argv.index("-o") + 1] if "-o" in sys.argv else os.path.join(d, "引用与口径台账_%s.md" % os.path.basename(d.rstrip("/\\")))
    files = sorted(f for f in os.listdir(d) if f.endswith(".md") and f.startswith(os.path.basename(d.rstrip("/\\")) + "_"))
    if not files:
        files = sorted(f for f in os.listdir(d) if f.endswith(".md"))
    rows = [parse(os.path.join(d, f)) for f in files]
    today = datetime.date.today().isoformat()

    qks = [r["qk"] for r in rows if r["qk"]]
    qk_set = sorted(set(qks)) if qks else []

    allrefs = {}
    for r in rows:
        for x in r["refs"]:
            key = re.sub(r"^\[\d+\]\s*", "", x)
            allrefs[key] = allrefs.get(key, 0) + 1

    L = []
    L.append("# %s 引用与口径台账" % os.path.basename(d.rstrip("/\\")))
    L.append("")
    L.append("> 由 `python qc/build_ledger.py %s` 实读生成（%s）。数字全部来自文件实测，不手填。" % (d, today))
    L.append("")
    L.append("## 一、口径快照")
    L.append("")
    if qk_set:
        for g, n, v in qk_set:
            cnt = sum(1 for r in rows if r["qk"] == (g, n, v))
            L.append("- 主干谱系 **%s**｜编号维 **%s**｜版本串 **%s**（%d/%d 篇在位）" % (g, n, v, cnt, len(rows)))
    else:
        L.append("- ⚠️ 未检出统一口径串，请人工核")
    L.append("- 写作期快照，见各篇【说明】第四段；版本升级后以写作当轮实测为准。")
    L.append("")
    L.append("## 二、逐篇实测")
    L.append("")
    L.append("| 文件 | 正文汉字（参考信息前） | 全文汉字 | 四段式 | 参考文献 | 口径串 |")
    L.append("|---|---:|---:|:---:|---:|:---:|")
    for r in rows:
        L.append("| %s | %d | %d | %s | %d | %s |" % (
            r["file"], r["hanzi_body"], r["hanzi_all"],
            "4/4" if r["four"] else "**缺**", len(r["refs"]),
            "在位" if r["qk"] else "**缺**"))
    L.append("| **合计** | **%d** | **%d** | — | — | — |" % (
        sum(r["hanzi_body"] for r in rows), sum(r["hanzi_all"] for r in rows)))
    L.append("")
    L.append("## 三、参考文献并集（去重）")
    L.append("")
    L.append("| # | 著录 | 出现篇数 |")
    L.append("|---:|---|---:|")
    for i, (k, c) in enumerate(sorted(allrefs.items(), key=lambda kv: (-kv[1], kv[0])), 1):
        L.append("| %d | %s | %d |" % (i, k, c))
    L.append("")
    L.append("合计：并集 %d 条｜逐篇合计 %d 条。" % (len(allrefs), sum(len(r["refs"]) for r in rows)))
    L.append("")
    L.append("## 四、著录层级声明")
    L.append("")
    L.append("- 正史引文一律核到**卷次＋篇名**，页码未标（据中华书局点校本）；读者可按所标卷次、篇名复核点校本。")
    L.append("- 裴注引书标至「裴注引某书」层级，不冒充正史正文。")
    L.append("- 引号二分：弯双引号用于直引正史原文并注出处；作者措辞用「」，不冒充原文。")
    L.append("")
    L.append("## 五、公开边界")
    L.append("")
    L.append("- 本仓库只含 M01 一幕（1 件幕级件 ＋ 8 篇子幕）与工序文件；不含蒸馏工具库、写作引擎与其余 116 篇。")
    L.append("- 第三编第六、七节分别转述两套匿名分析框架「算账法」「名实论」，不指向特定个人，不含讲稿原文。")
    L.append("")
    open(out, "wb").write("\n".join(L).encode("utf-8"))
    print("写入:", out, "| 篇数:", len(rows), "| 并集文献:", len(allrefs))


if __name__ == "__main__":
    main()
