# -*- coding: utf-8 -*-
"""从 3520 道题里抽取英语词汇（单词 + 高频词组），合并人工释义，输出 vocab.json / 单词表.csv。"""
import json, re, collections, os

BASE = os.path.dirname(os.path.abspath(__file__))

STOP = set("""a an the and or but if when while of to in on at by for with from into over under after before
as is are was were be been being do does did has have had can could will would shall should may might must
not no nor than then that this these those it its they them their there here what which who whom whose how
why all any both each few more most other some such only own same so too very s t just also about above
across again against among around because below between during each further how once out same she he him her
his hers itself me my we us our you your yours i up down off than too until while who whom whose within
without upon per via etc e g ie eg cm mm km kg lb ft hour hours day days year years part parts""".split())


def load_questions():
    merged = {}
    for f in ("questions.jsonl", "missing.jsonl", "answers.jsonl"):
        p = os.path.join(BASE, f)
        if not os.path.exists(p):
            continue
        for line in open(p, encoding="utf-8"):
            line = line.strip()
            if line:
                d = json.loads(line)
                merged[d["n"]] = d
    return [merged[n] for n in sorted(merged)]


def opt_texts(q):
    o = q.get("options") or []
    d = {}
    for i in range(0, len(o) - 1, 2):
        d[str(o[i]).strip()] = o[i + 1]
    return d


def clean(s):
    return re.sub(r"\s+", " ", s or "").strip()


def main():
    from vocab_gloss import WORDS, PHRASES

    qs = load_questions()
    word_cnt = collections.Counter()
    word_ex = collections.defaultdict(list)
    bigram_cnt = collections.Counter()
    bigram_ex = collections.defaultdict(list)

    for q in qs:
        en = clean(q["q"])
        cn = clean(opt_texts(q).get(q.get("answer", ""), ""))
        tokens = re.findall(r"[A-Za-z][A-Za-z'\-]*", en)
        low = [t.lower().strip("'-") for t in tokens]
        pos = [i for i, t in enumerate(low) if t and t not in STOP and len(t) >= 3]
        for i in pos:
            w = low[i]
            word_cnt[w] += 1
            if len(word_ex[w]) < 2:
                word_ex[w].append((q["n"], en, cn))
        for a, b in zip(pos, pos[1:]):
            if b == a + 1:
                bg = low[a] + " " + low[b]
                bigram_cnt[bg] += 1
                if len(bigram_ex[bg]) < 2:
                    bigram_ex[bg].append((q["n"], en, cn))

    content = collections.Counter()
    upper_cnt = collections.Counter()
    for q in qs:
        toks = re.findall(r"[A-Za-z][A-Za-z'\-]*", clean(q["q"]))
        for i, t in enumerate(toks):
            w = t.lower().strip("'-")
            if not w or len(w) < 3 or w in STOP:
                continue
            content[w] += 1
            if i > 0 and t.isupper() and len(t) <= 6:
                upper_cnt[w] += 1
    upper = {w for w, c in upper_cnt.items() if c >= max(2, 0.6 * content[w]) and len(w) <= 6}

    def disp(w):
        return w.upper() if w in upper else w

    words = []
    for w, c in word_cnt.most_common():
        zh = WORDS.get(w, "")
        words.append({
            "t": disp(w), "k": w, "w": c, "zh": zh,
            "ex": [{"n": n, "en": e, "cn": z} for n, e, z in word_ex[w]],
        })
    phrases = []
    for bg, c in bigram_cnt.most_common():
        if c < 3:
            continue
        zh = PHRASES.get(bg, "")
        phrases.append({
            "t": bg, "k": bg, "w": c, "zh": zh,
            "ex": [{"n": n, "en": e, "cn": z} for n, e, z in bigram_ex[bg]],
        })

    # 用于刷题：带中文释义的条目（单词按频次，词组按频次），最多 600 条
    vocab = [v for v in words if v["zh"]] + [p for p in phrases if p["zh"]]
    vocab.sort(key=lambda v: -v["w"])
    vocab = vocab[:600]

    json.dump({"words": words, "phrases": phrases},
              open(os.path.join(BASE, "vocab.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    # 单词表 CSV（全部单词，带释义与例句）
    import csv
    with open(os.path.join(BASE, "单词表.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["单词", "出现次数", "中文释义", "例句", "例句译文", "题号"])
        for v in words:
            ex = v["ex"][0] if v["ex"] else {}
            w.writerow([v["t"], v["w"], v["zh"], ex.get("en", ""), ex.get("cn", ""), ex.get("n", "")])
    print("words", len(words), "with_zh", sum(1 for v in words if v["zh"]),
          "phrases", len(phrases), "with_zh", sum(1 for p in phrases if p["zh"]),
          "vocab", len(vocab))


if __name__ == "__main__":
    main()
