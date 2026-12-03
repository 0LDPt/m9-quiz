# -*- coding: utf-8 -*-
"""抓取词性、中文释义（有道 suggest）、英文释义（dictionaryapi.dev），做成本地缓存。"""
import json, os, re, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

BASE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(BASE, "gloss_cache.json")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130.0 Safari/537.36"


def get(url, timeout=10):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


POS_ZH = {
    "n": "n.", "v": "v.", "vt": "vt.", "vi": "vi.", "adj": "adj.", "adv": "adv.",
    "prep": "prep.", "conj": "conj.", "pron": "pron.", "num": "num.", "art": "art.",
    "int": "int.", "abbr": "abbr.", "aux": "aux.", "modal": "modal v.",
}
POS_EN = {
    "noun": "n.", "verb": "v.", "adjective": "adj.", "adverb": "adv.",
    "preposition": "prep.", "conjunction": "conj.", "pronoun": "pron.",
    "numeral": "num.", "article": "art.", "interjection": "int.",
    "determiner": "det.", "exclamation": "int.",
}


def parse_youdao(word):
    """返回 (pos, 中文释义)。"""
    url = "https://dict.youdao.com/suggest?q=" + urllib.parse.quote(word) + "&num=5&doctype=json"
    raw = get(url)
    d = json.loads(raw)
    entries = ((d.get("data") or {}).get("entries") or [])
    if not entries:
        return "", ""
    pick = None
    for e in entries:
        if (e.get("entry") or "").lower() == word.lower():
            pick = e
            break
    if pick is None:
        for e in entries:
            if (e.get("entry") or "").lower().startswith(word.lower()):
                pick = e
                break
    if pick is None:
        pick = entries[0]
    explain = (pick.get("explain") or "").strip()
    if not explain:
        return "", ""
    # 取第一段（同一词性下的一条释义）
    parts = [p.strip() for p in re.split(r"[;；]", explain) if p.strip()]
    first = parts[0] if parts else explain
    m = re.match(r"^([a-zA-Z]+)\.\s*(.*)$", first)
    if m:
        pos_raw = m.group(1).lower()
        pos = POS_ZH.get(pos_raw, pos_raw + ".")
        zh = m.group(2).strip()
    else:
        pos = ""
        zh = first
    zh = zh.strip(" ；;，,")
    if len(zh) > 60:
        zh = zh[:60]
    return pos, zh


def parse_datamuse(word):
    """返回 (pos, 英文释义)。数据来自 datamuse（词典释义，无需 key）。"""
    url = "https://api.datamuse.com/words?sp=" + urllib.parse.quote(word) + "&md=d&max=1"
    raw = get(url, timeout=8)
    d = json.loads(raw)
    if not isinstance(d, list) or not d:
        return "", ""
    for entry in d:
        if (entry.get("word") or "").lower() != word.lower():
            continue
        for df in (entry.get("defs") or []):
            if "\t" in df:
                tag, txt = df.split("\t", 1)
            else:
                tag, txt = "", df
            tag = tag.strip().lower()
            pos = {"n": "n.", "v": "v.", "adj": "adj.", "adv": "adv.", "u": ""}.get(tag, (tag + ".") if tag else "")
            txt = txt.strip()
            low = txt.lower()
            if "acronym used to remember" in low or low.startswith("(mnemonic)"):
                # WordNet 里的记忆口诀（如 BOLTS 地图要素），不适合做题
                continue
            if len(txt) > 150:
                txt = txt[:150].rsplit(" ", 1)[0] + "…"
            if txt:
                return pos, txt
    return "", ""

def lookup(word):
    out = {"pos": "", "zh": "", "en": "", "pos_en": ""}
    for attempt in range(2):
        try:
            out["pos"], out["zh"] = parse_youdao(word)
            break
        except Exception:
            time.sleep(0.5 + attempt)
    for attempt in range(2):
        try:
            out["pos_en"], out["en"] = parse_datamuse(word)
            break
        except Exception:
            time.sleep(0.4 + attempt)
    return out


def main():
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 1500
    vocab = json.load(open(os.path.join(BASE, "vocab.json"), encoding="utf-8"))
    cache = {}
    if os.path.exists(CACHE):
        try:
            cache = json.load(open(CACHE, encoding="utf-8"))
        except Exception:
            cache = {}
    words = [v["k"] for v in vocab["words"]][:limit]
    todo = [w for w in words if w not in cache]
    print("total", len(words), "cached", len(words) - len(todo), "todo", len(todo), flush=True)

    done = 0

    def work(w):
        nonlocal done
        r = lookup(w)
        done += 1
        if done % 50 == 0:
            print("progress", done, "/", len(todo), w, r["pos"], r["zh"][:20], flush=True)
        return w, r

    with ThreadPoolExecutor(max_workers=6) as ex:
        for w, r in ex.map(work, todo):
            cache[w] = r
            if done % 200 == 0:
                json.dump(cache, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False)

    json.dump(cache, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False)
    ok_zh = sum(1 for v in cache.values() if v.get("zh"))
    ok_en = sum(1 for v in cache.values() if v.get("en"))
    print("DONE cache", len(cache), "with_zh", ok_zh, "with_en", ok_en, flush=True)


if __name__ == "__main__":
    main()
