# -*- coding: utf-8 -*-
import sys, os, json, asyncio, time
sys.path.insert(0, r"D:\DeepSeek\tts\libs")
import edge_tts

BASE = r"D:\DeepSeek\caucm9"
AUD = os.path.join(BASE, "audio")
os.makedirs(AUD, exist_ok=True)
VOICE = "en-US-AriaNeural"
items = json.load(open(os.path.join(BASE, "listening_items.json"), encoding="utf-8"))

def clean(s):
    return s.replace("- ", " ").replace(" -", " ").replace("--", " ").strip()

sem = asyncio.Semaphore(5)
fail = []

async def one(it):
    out = os.path.join(AUD, "L%03d.mp3" % it["id"])
    if os.path.exists(out) and os.path.getsize(out) > 2000:
        return
    text = clean(it["script"])
    for attempt in range(4):
        async with sem:
            try:
                c = edge_tts.Communicate(text, VOICE, rate="-5%")
                await c.save(out)
                if os.path.getsize(out) > 2000:
                    return
            except Exception as e:
                fail.append((it["id"], str(e)[:80]))
                await asyncio.sleep(1.2 * (attempt + 1))
    print("FAIL", it["id"])

async def main():
    t0 = time.time()
    await asyncio.gather(*[one(it) for it in items])
    print("DONE %d items in %.1fs" % (len(items), time.time() - t0))
    missing = [it["id"] for it in items if not os.path.exists(os.path.join(AUD, "L%03d.mp3" % it["id"]))]
    print("MISSING", missing[:20], len(missing))

asyncio.run(main())
