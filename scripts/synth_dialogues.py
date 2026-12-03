# -*- coding: utf-8 -*-
"""把 listening_dialogues.json 里每段对话按角色合成为一条 MP3。
   A 角色用 en-US-AriaNeural，B 角色用 en-US-GuyNeural，逐句合成后顺序拼接 MP3 帧。
   输出 D:\DeepSeek\caucm9\audio\D001.mp3 ...
"""
import asyncio, io, json, os, sys
sys.path.insert(0, r"D:\DeepSeek\tts\libs")
import edge_tts

BASE = r"D:\DeepSeek\caucm9"
VOICE = {"A": "en-US-AriaNeural", "B": "en-US-GuyNeural"}
RATE = "-5%"


async def speak(text, voice):
    last = None
    for attempt in range(4):
        try:
            c = edge_tts.Communicate(text, voice, rate=RATE)
            buf = io.BytesIO()
            async for chunk in c.stream():
                if chunk["type"] == "audio":
                    buf.write(chunk["data"])
            data = buf.getvalue()
            if len(data) > 500:
                return data
            last = Exception("short audio %d" % len(data))
        except Exception as e:
            last = e
            await asyncio.sleep(1.0 + attempt)
    raise last


async def one(item, idx, sem):
    path = os.path.join(BASE, "audio", "D%03d.mp3" % idx)
    if os.path.exists(path) and os.path.getsize(path) > 3000:
        return path, os.path.getsize(path), "skip"
    async with sem:
        parts = []
        for ln in item["lines"]:
            data = await speak(ln["t"], VOICE.get(ln["sp"], "en-US-AriaNeural"))
            parts.append(data)
        blob = b"".join(parts)
        tmp = path + ".part"
        with open(tmp, "wb") as f:
            f.write(blob)
        os.replace(tmp, path)
        return path, len(blob), "new"


async def main():
    items = json.load(io.open(os.path.join(BASE, "listening_dialogues.json"), encoding="utf-8"))
    sem = asyncio.Semaphore(5)
    todo = [one(it, i, sem) for i, it in enumerate(items, start=1)]
    done = await asyncio.gather(*todo, return_exceptions=True)
    ok = 0
    total = 0
    errs = []
    for i, r in enumerate(done, start=1):
        if isinstance(r, Exception):
            errs.append((i, repr(r)))
        else:
            ok += 1
            total += r[1]
    print("DONE", ok, "/", len(items), "bytes", total, "fail", len(errs))
    for e in errs[:10]:
        print("ERR", e)


if __name__ == "__main__":
    asyncio.get_event_loop().run_until_complete(main())
