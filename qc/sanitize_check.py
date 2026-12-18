#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""公开前脱敏自检（只报告，不改文）

用法：
    python sanitize_check.py <文件或目录> [...]

四类禁入串：
  A 本地路径与运行环境：盘符绝对路径、workbuddy 等运行目录、内部工程目录名
  B 私有语料与内部编号：知识库卷号「卷N」、专家包／蒸馏库／云聊 等字样
  C 凭据：sk- / ghp_ / AKIA / Bearer 等
  D 个人信息：邮箱、手机号

命中逐条打印「文件:行号:类别:片段」，退出码 1；0 命中退出码 0。
"""
import os
import re
import sys

PATTERNS = [
    ("A", "盘符绝对路径", r"(?<![A-Za-z])[A-Za-z]:[\\/][^\s\"'`）)]{0,60}"),
    ("A", "运行环境目录", r"(?i)(workbuddy|codebuddy|\.workbuddy)"),
    ("A", "内部工程目录", r"(分幕深析层|13_魏晋南北朝工程|_distill|_qc[/\\])"),
    ("B", "知识库卷号", r"卷\s*\d+"),
    ("B", "内部语料字样", r"(专家包|蒸馏库|群聊蒸馏|云聊|工具台账|materialist-historian)"),
    ("C", "疑似凭据", r"(sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|Bearer\s+[A-Za-z0-9._-]{16,})"),
    ("D", "邮箱", r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    ("D", "手机号", r"(?<!\d)1[3-9]\d{9}(?!\d)"),
    ("E", "私人称谓", r"(老郭|道长|星雨|锐哥|面包人|皮卡玖|sswww|风起地)"),
]
COMPILED = [(k, nm, re.compile(p)) for k, nm, p in PATTERNS]


def iter_files(paths):
    for p in paths:
        if os.path.isdir(p):
            for root, _, files in os.walk(p):
                if ".git" in root.replace("\\", "/").split("/"):
                    continue
                for fn in sorted(files):
                    if fn.lower().endswith((".md", ".py", ".txt", ".json")):
                        yield os.path.join(root, fn)
        else:
            yield p


def main():
    paths = sys.argv[1:]
    if not paths:
        print(__doc__)
        return 2
    hits = 0
    nfile = 0
    for fp in iter_files(paths):
        if os.path.basename(fp) == "sanitize_check.py":
            continue          # 本文件自身含正则字面量，不计
        nfile += 1
        try:
            t = open(fp, "rb").read().decode("utf-8")
        except UnicodeDecodeError:
            print("!! 非 UTF-8 文件:", fp)
            hits += 1
            continue
        for ln, line in enumerate(t.split("\n"), 1):
            for kind, nm, rx in COMPILED:
                for m in rx.finditer(line):
                    hits += 1
                    s = max(0, m.start() - 20)
                    e = min(len(line), m.end() + 20)
                    print("%s:%d: [%s %s] …%s…" % (fp, ln, kind, nm, line[s:e]))
    print("扫描文件 %d 个｜命中 %d 处｜%s" % (nfile, hits, "OK（0 命中）" if hits == 0 else "须逐条人工判"))
    return 0 if hits == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
