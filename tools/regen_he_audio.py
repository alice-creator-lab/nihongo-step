"""重製含「へ」的例句音檔。

問題：kana 內有「へ」時，Azure 會把詞中的へ讀成助詞 e（部屋 → このえや）。
解法：這批句子改用 ja（漢字）合成，Azure 會讀對 部屋＝へや、助詞へ＝e。
資料不用改（畫面照舊顯示 ja／kana），只換音檔。
"""
import json, os, re, sys

ROOT = "/home/admin/.hermes/profiles/friend/workspace/nihongo-step"
sys.path.insert(0, os.path.join(ROOT, "tools"))
import make_audio as MA

MA.ENGINE = "azure"
MA.RATE = ""

manifest = json.load(open(f"{ROOT}/data/audio.json", encoding="utf-8"))
todo = []
for f in sorted(os.listdir(f"{ROOT}/data")):
    m = re.match(r"lesson-(L\d+)\.json$", f)
    if not m:
        continue
    lid = m.group(1)
    les = json.load(open(f"{ROOT}/data/{f}", encoding="utf-8"))
    mf = manifest.get(lid, {})
    for di, dg in enumerate(les.get("dialogues", [])):
        for li, line in enumerate(dg.get("lines", [])):
            if "へ" in (line.get("kana") or ""):
                todo.append((lid, f"d{di}-l{li}", line, MA.voice_for(line.get("who"))))
    for pi, pat in enumerate(les.get("patterns", [])):
        for ei, ex in enumerate(pat.get("ex", [])):
            if "へ" in (ex.get("kana") or ""):
                todo.append((lid, f"p{pi}-e{ei}", ex, MA.voice_for(None)))
    for gi, sec in enumerate(les.get("grammar", [])):
        for ei, ex in enumerate(sec.get("ex", [])):
            if "へ" in (ex.get("kana") or ""):
                todo.append((lid, f"g{gi}-e{ei}", ex, MA.voice_for(None)))
    for li, it in enumerate(les.get("listening", [])):
        if "へ" in (it.get("kana") or ""):
            todo.append((lid, f"l{li}", it, MA.voice_for(None)))

print("待重製", len(todo), flush=True)
done = 0
for lid, key, item, voice in todo:
    rel = manifest.get(lid, {}).get(key)
    if not rel:
        print("  跳過（manifest 無記錄）", lid, key)
        continue
    out = os.path.join(ROOT, rel)
    text = item.get("ja") or item.get("kana")
    try:
        MA.synth_azure(voice, text, out)
        done += 1
        if done % 20 == 0:
            print("  ...", done, flush=True)
    except Exception as e:
        print("  失敗", lid, key, e)
print("完成", done)
