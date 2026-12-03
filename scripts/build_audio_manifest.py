# -*- coding: utf-8 -*-
"""Collect all English texts that need bundled audio and write audio_texts.json.

Naming: fnv1a32(normalized text) twice -> 16 hex chars -> audio/<hash>.mp3
(the same hashing is implemented in quiz_template.html).
"""
import json, os, re

B = r"D:\DeepSeek\caucm9"
EN = re.compile(r"[A-Za-z]")
CJK = re.compile(r"[\u4e00-\u9fff]")


def norm(t):
    return " ".join(str(t).split())


def fnv2(s, seed, prime):
    h = seed & 0xFFFFFFFF
    for b in s.encode("utf-8"):
        h ^= b
        h = (h * prime) & 0xFFFFFFFF
    return h


def text_hash(t):
    a = "%08x" % fnv2(t, 0x811C9DC5, 0x01000193)
    b = "%08x" % fnv2(t, 0x01000193, 0x811C9DC5)
    return a + b


def main():
    qs = {}
    for f in ["questions.jsonl", "missing.jsonl"]:
        p = os.path.join(B, f)
        if not os.path.exists(p):
            continue
        for line in open(p, encoding="utf-8"):
            line = line.strip()
            if line:
                r = json.loads(line)
                qs[int(r["n"])] = r

    items = {}   # hash -> text
    stats = {"stem": 0, "opt": 0, "word": 0, "ex": 0}

    def add(t, kind):
        t = norm(t)
        if not t or not EN.search(t):
            return
        items.setdefault(text_hash(t), t)
        stats[kind] = stats.get(kind, 0) + 1

    for n in range(1, 3521):
        r = qs.get(n)
        if not r:
            continue
        q = norm(r["q"])
        if not CJK.search(q):
            add(q, "stem")
        for o in zip(r["options"][0::2], r["options"][1::2]):
            txt = norm(o[1])
            if not CJK.search(txt):
                add(txt, "opt")

    vp = os.path.join(B, "vocab2.json")
    if os.path.exists(vp):
        v = json.load(open(vp, encoding="utf-8"))
        pool = [x for x in (v.get("words") or []) + (v.get("phrases") or []) if x.get("zh")]
        pool.sort(key=lambda x: -x.get("w", 0))
        pool = pool[:1800]
        for x in pool:
            add(x.get("t", ""), "word")
            ex = (x.get("ex") or [])
            if ex:
                add(ex[0].get("en", ""), "ex")

    items = {h: t for h, t in items.items() if t.strip()}
    out = [{"h": h, "t": t} for h, t in sorted(items.items())]
    json.dump(out, open(os.path.join(B, "audio_texts.json"), "w", encoding="utf-8"), ensure_ascii=False)
    chars = sum(len(x["t"]) for x in out)
    print("unique", len(out), "chars", chars, stats)


if __name__ == "__main__":
    main()
