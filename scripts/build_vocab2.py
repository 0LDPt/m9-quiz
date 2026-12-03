# -*- coding: utf-8 -*-
"""合并：题库词频 + 人工释义 + 有道/词源缓存 → vocab2.json（含词性、中文释义、英文释义）。"""
import json, os, sys

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)

from vocab_gloss import WORDS, PHRASES
import fetch_gloss


def main():
    vocab = json.load(open(os.path.join(BASE, "vocab.json"), encoding="utf-8"))
    cache = {}
    p = os.path.join(BASE, "gloss_cache.json")
    if os.path.exists(p):
        cache = json.load(open(p, encoding="utf-8"))

    words = vocab.get("words") or []
    phrases = vocab.get("phrases") or []

    items = []
    missing_zh = 0
    for v in words:
        key = v["k"]
        c = cache.get(key) or {}
        zh = WORDS.get(key) or c.get("zh") or ""
        if not zh:
            missing_zh += 1
            continue
        pos = c.get("pos") or c.get("pos_en") or ""
        en = c.get("en") or ""
        items.append({
            "t": v["t"], "k": key, "w": v.get("w", 0), "pos": pos,
            "zh": zh, "en": en,
            "ex": [{"n": e["n"], "en": e["en"], "cn": e["cn"]} for e in (v.get("ex") or [])[:2]],
        })

    # 词组：人工释义 + 补充英文释义
    ph_items = []
    for ph in phrases:
        key = ph["k"]
        zh = PHRASES.get(key) or ""
        if not zh:
            continue
        c = cache.get(key)
        if c is None:
            try:
                c = fetch_gloss.lookup(key)
            except Exception:
                c = {"pos": "", "zh": "", "en": ""}
            cache[key] = c
        ph_items.append({
            "t": ph["t"], "k": key, "w": ph.get("w", 0), "pos": "词组",
            "zh": zh, "en": c.get("en") or "",
            "ex": [{"n": e["n"], "en": e["en"], "cn": e["cn"]} for e in (ph.get("ex") or [])[:2]],
        })

    items.sort(key=lambda x: -x["w"])
    ph_items.sort(key=lambda x: -x["w"])
    out = {"words": items, "phrases": ph_items}
    json.dump(out, open(os.path.join(BASE, "vocab2.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=0)
    json.dump(cache, open(os.path.join(BASE, "gloss_cache.json"), "w", encoding="utf-8"),
              ensure_ascii=False)

    # CSV
    import csv
    with open(os.path.join(BASE, "单词表.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["单词/词组", "出现次数", "词性", "中文释义", "英文释义", "例句", "例句译文", "题号"])
        for it in items + ph_items:
            ex = it["ex"][0] if it["ex"] else {}
            w.writerow([it["t"], it["w"], it["pos"], it["zh"], it["en"],
                        ex.get("en", ""), ex.get("cn", ""), ex.get("n", "")])

    with_zh = len(items) + len(ph_items)
    with_en = sum(1 for it in items + ph_items if it["en"])
    print("words", len(items), "phrases", len(ph_items), "total", with_zh,
          "with_en", with_en, "skipped_no_zh", missing_zh)


if __name__ == "__main__":
    main()
