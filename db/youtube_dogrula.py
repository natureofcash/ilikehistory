"""youtube_ref adaylarini oembed ile dogrular: baslik + kanal gercekten var mi."""
import json
import urllib.request
import urllib.parse

ADAYLAR = [
    ("ankara-kalesi", "PUZTemh-2yk"),
    ("ankara-kalesi", "7hOTuCWw2Qs"),
    ("ankara-kalesi", "xWor3MDx4S0"),
    ("ankara-kalesi", "iN_rsfIfIgc"),
    ("anadolu-medeniyetleri-muzesi", "NC_rLfNczCU"),
    ("anadolu-medeniyetleri-muzesi", "meKQO4p2r9s"),
    ("anadolu-medeniyetleri-muzesi", "ctGaTvD6zGw"),
    ("augustus-tapinagi", "sVVZ3s0ADkM"),
    ("augustus-tapinagi", "ShRPqhMbxTg"),
    ("augustus-tapinagi", "dq3oXR6ssqU"),
    ("haci-bayram-veli-camii", "caj2js5b_bM"),
    ("haci-bayram-veli-camii", "wfUsfr18M_4"),
]

sonuc = []
for slug, vid in ADAYLAR:
    adres = "https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote(
        f"https://www.youtube.com/watch?v={vid}", safe=""
    )
    istek = urllib.request.Request(adres, headers={"User-Agent": "ILikeHistory/0.1"})
    try:
        with urllib.request.urlopen(istek, timeout=25) as y:
            d = json.load(y)
        sonuc.append(
            {"slug": slug, "video_id": vid, "baslik": d.get("title"),
             "kanal": d.get("author_name"), "durum": "var"}
        )
        print(f"VAR  {slug:32} {vid}  {d.get('author_name')}  |  {d.get('title')[:60]}")
    except Exception as e:
        sonuc.append({"slug": slug, "video_id": vid, "durum": f"yok: {e}"})
        print(f"YOK  {slug:32} {vid}  {e}")

json.dump(sonuc, open("C:/Users/Kıvanç/.abacusai-bot/session-home/youtube-adaylar.json", "w",
                      encoding="utf-8"), ensure_ascii=False, indent=1)
print("var:", sum(1 for s in sonuc if s["durum"] == "var"), "/", len(sonuc))
