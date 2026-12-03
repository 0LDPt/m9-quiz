# -*- coding: utf-8 -*-
"""Synthesize bundled audio for all English texts (audio_texts.json) with edge-tts.

Resumable: existing non-empty mp3 files are skipped. Writes progress log.
"""
import asyncio, json, os, sys, time

sys.path.insert(0, r"D:\DeepSeek\tts\libs")
import edge_tts  # noqa: E402

B = r"D:\DeepSeek\caucm9"
OUT = os.path.join(B, "audio")
ITEMS = os.path.join(B, "audio_texts.json")
VOICE = "en-US-AriaNeural"
RATE = "-5%"
CONC = 10
RETRY = 4

done = 0
fail = 0
t0 = time.time()
lock = asyncio.Lock()


async def synth_one(item, sem):
    global done, fail
    path = os.path.join(OUT, item["h"] + ".mp3")
    if os.path.exists(path) and os.path.getsize(path) > 2000:
        async with lock:
            done += 1
        return
    async with sem:
        for attempt in range(RETRY):
            try:
                comm = edge_tts.Communicate(item["t"], VOICE, rate=RATE)
                data = b""
                async for chunk in comm.stream():
                    if chunk["type"] == "audio":
                        data += chunk["data"]
                if len(data) > 1000:
                    tmp = path + ".part"
                    with open(tmp, "wb") as f:
                        f.write(data)
                    os.replace(tmp, path)
                    async with lock:
                        done += 1
                        if done % 100 == 0:
                            el = time.time() - t0
                            print("progress", done, "fail", fail, "elapsed %.0fs" % el, flush=True)
                    return
            except Exception as e:  # noqa: BLE001
                if attempt == RETRY - 1:
                    async with lock:
                        fail += 1
                        print("FAIL", item["h"], repr(e)[:120], flush=True)
                else:
                    await asyncio.sleep(1.5 * (attempt + 1))


async def main():
    items = json.load(open(ITEMS, encoding="utf-8"))
    os.makedirs(OUT, exist_ok=True)
    sem = asyncio.Semaphore(CONC)
    await asyncio.gather(*[synth_one(it, sem) for it in items])
    print("DONE", done, "fail", fail, "elapsed %.0fs" % (time.time() - t0), flush=True)


if __name__ == "__main__":
    asyncio.run(main())
