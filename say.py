# SPDX-License-Identifier: GPL-3.0-only
import datetime
import json
import os
import pathlib
import sys
import urllib.request

KOK = pathlib.Path(__file__).resolve().parent
ADRES = "https://api.github.com/repos/archive-os/sayac/releases/tags/sayac"
ALANLAR = ("aktif", "indirme")
ISINMA = 14
KAT = 3
EN_AZ = 20
SUREN = 3


def oku():
    istek = urllib.request.Request(ADRES, headers={"User-Agent": "archiveos-sayac", "Accept": "application/vnd.github+json"})
    if os.environ.get("GITHUB_TOKEN"):
        istek.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    with urllib.request.urlopen(istek, timeout=30) as yanit:
        dosyalar = {d["name"]: d["download_count"] for d in json.load(yanit)["assets"]}
    return {alan: int(dosyalar[alan + ".txt"]) for alan in ALANLAR}


def supheli(gecmis, alan, deger):
    son = [g[alan] for g in gecmis if g[alan] is not None][-7:]
    return bool(son) and deger > max(EN_AZ, KAT * sum(son) / len(son), 1.5 * son[-1])


def gun_ekle(gecmis, toplam, bugun):
    gun = (bugun - datetime.timedelta(days=1)).isoformat()
    if gecmis and gecmis[-1]["gun"] >= gun:
        return []
    kayit = {"gun": gun, "toplam": toplam, "bekleyen": {}}
    if not gecmis:
        kayit.update(dict.fromkeys(ALANLAR, None))
        gecmis.append(kayit)
        return []
    onceki = gecmis[-1]
    aralik = (datetime.date.fromisoformat(gun) - datetime.date.fromisoformat(onceki["gun"])).days
    for alan in ALANLAR:
        fark = toplam[alan] - onceki["toplam"][alan]
        if fark < 0:
            fark = toplam[alan]
        deger = round(fark / aralik) if alan == "aktif" else fark
        kayit[alan] = deger
        if supheli(gecmis, alan, deger):
            kayit[alan] = None
            kayit["bekleyen"][alan] = deger
    gecmis.append(kayit)
    for alan in list(kayit["bekleyen"]):
        son = gecmis[-SUREN:]
        if len(son) == SUREN and all(alan in g["bekleyen"] for g in son):
            for g in son:
                g[alan] = g["bekleyen"].pop(alan)
    return list(kayit["bekleyen"])


def karar_ver(gecmis, karar):
    for kayit in gecmis:
        if karar == "gercek":
            kayit.update(kayit["bekleyen"])
        kayit["bekleyen"] = {}


def ozet(gecmis):
    aktif = [g for g in gecmis if g["aktif"] is not None]
    indirme = [g["indirme"] for g in gecmis if g["indirme"] is not None]
    acik = len(gecmis) > ISINMA
    return {
        "gun": aktif[-1]["gun"] if acik and aktif else None,
        "aktif": aktif[-1]["aktif"] if acik and aktif else None,
        "indirme": sum(indirme) if acik and indirme else None,
    }


def tablo(gecmis):
    satirlar = ["| Gün | Aktif | İndirme |", "|---|---|---|"]
    for g in reversed(gecmis[-30:]):
        hucre = [f"{g['bekleyen'][a]} (bekliyor)" if a in g["bekleyen"] else "–" if g[a] is None else str(g[a]) for a in ALANLAR]
        satirlar.append(f"| {g['gun']} | {hucre[0]} | {hucre[1]} |")
    return "\n".join(satirlar)


def readme_yaz(gecmis):
    dosya = KOK / "README.md"
    bas, orta = dosya.read_text().split("<!-- tablo -->\n")[0], "<!-- tablo -->\n"
    dosya.write_text(bas + orta + tablo(gecmis) + "\n")


def main():
    dosya = KOK / "gecmis.json"
    gecmis = json.loads(dosya.read_text()) if dosya.exists() else []
    karar = os.environ.get("KARAR", "")
    if karar in ("gercek", "sahte"):
        karar_ver(gecmis, karar)
        bekleyen = []
    else:
        bekleyen = gun_ekle(gecmis, oku(), datetime.datetime.now(datetime.timezone.utc).date())
    dosya.write_text(json.dumps(gecmis, ensure_ascii=False, indent=1) + "\n")
    (KOK / "sayi.json").write_text(json.dumps(ozet(gecmis)) + "\n")
    readme_yaz(gecmis)
    if bekleyen:
        print("Anormal artış bekletiliyor: " + ", ".join(bekleyen))


if __name__ == "__main__":
    sys.exit(main())
