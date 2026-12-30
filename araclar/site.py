"""Siteyi oyun depolarından günceller: ad ve kısa açıklama (9 dil), ikon, ekran görüntüleri, gizlilik ve şartlar.

  python -X utf8 araclar/site.py                        bütün oyunları yenile
  python -X utf8 araclar/site.py ekle <Depo> [<kod>]    yeni oyun ekle (kod: adreslerde görünen kısa ad, sonradan değişmez)
  python -X utf8 araclar/site.py yayinda <kod>          Google Play düğmesini aç (oyun herkese açılınca)

Oyun depoları bu klasörün yanında durur (../<Depo>). Kaynak: docs/magaza/. Depo ya da dosya yoksa sitedeki eskisi kalır.
Commit ve push yapmaz. Sıra, renk ve seçilen görüntüler oyunlar.json içinden elle değişir. Gerekli: Pillow.
"""
import html, json, pathlib, re, sys
from PIL import Image

KOK = pathlib.Path(__file__).resolve().parent.parent
DILLER = ["en", "tr", "de", "fr", "it", "es", "pt", "pl", "id"]
LISTE, VERI = KOK / "oyunlar.json", KOK / "oyunlar.js"
KAYNAK = KOK / "araclar" / "kaynak"  # politika ve şartların oyun depolarındaki hali, aynen
DIL_ADI = {"en": "English", "tr": "Türkçe", "de": "Deutsch", "fr": "Français", "it": "Italiano", "es": "Español", "pt": "Português", "pl": "Polski", "id": "Indonesia"}


def metin(yol):
    """metin_<dil>.md: '##' başlıklarının altındaki ilk iki metin, ad ve kısa açıklama."""
    parca = [p.strip() for p in re.split(r"(?m)^##[^\n]*\n", yol.read_text(encoding="utf8"))[1:]]
    return parca[0], parca[1]


def ekranlar(m, dil):
    for k in (m / dil / "ekran", m / "ekran" / dil, m / "ekran" if dil == "tr" else None):
        if k and (bulunan := sorted(k.glob("*.png"))):
            return bulunan
    return []


def ana_renk(ikon):
    r, g, b = Image.open(ikon).convert("RGB").resize((64, 64)).getpixel((2, 32))
    return f"#{r:02X}{g:02X}{b:02X}"


def koyu_mu(renk):
    r, g, b = (int(renk[i:i + 2], 16) / 255 for i in (1, 3, 5))
    d = [c / 12.92 if c <= .03928 else ((c + .055) / 1.055) ** 2.4 for c in (r, g, b)]
    return .2126 * d[0] + .7152 * d[1] + .0722 * d[2] < .2


def bolumler(yol):
    """Kaynak sayfadaki diller: {dil: (lang, başlık, tarih, kalan metin)}. Başlık 'Oyun: Belge', ardından tarih satırı gelir."""
    s = {}
    for dil, lang, ic in re.findall(r'(?s)<section id="(\w+)" lang="([^"]+)">(.*?)</section>', yol.read_text(encoding="utf8")):
        s[dil] = (lang, *re.fullmatch(r"(?s)\s*<h1>(.*?)</h1>\s*<p>(.*?)</p>(.*)", ic).groups())
    return s


def bol(ad):
    """Uzun Almanca belge adları dar telefonda doğru yerden bölünsün."""
    return ad.replace("Datenschutzerk", "Datenschutz&shy;erk").replace("Nutzungsbed", "Nutzungs&shy;bed")


def belgeler(o, koyu, eksik):
    """Politika ve şartları ortak tasarıma (belge.css, belge.js) yerleştirir. Metne dokunmaz."""
    kod = o["kod"]
    b = {ad: bolumler(KAYNAK / f"{kod}-{ad}.html") for ad in ("gizlilik", "sartlar") if (KAYNAK / f"{kod}-{ad}.html").exists()}
    secenek = "".join(f'<option value="{d}" lang="{d}">{a}</option>' for d, a in DIL_ADI.items())
    for ad, diller in b.items():
        eksik += [f"{kod}-{ad}: {d} bölümü yok" for d in DILLER if d not in diller]
        govde = ""
        for dil in [d for d in DILLER if d in diller]:
            lang, baslik, tarih, metin_ = diller[dil]
            sekme = "".join(f'<a href="{kod}-{a}.html#{dil}"{" aria-current=" + chr(34) + "page" + chr(34) if a == ad else ""}>{bol(re.split(r" ?: ", s[dil][1], maxsplit=1)[1])}</a>'
                            for a, s in b.items() if dil in s)
            govde += f"""
<section id="{dil}" lang="{lang}">
<div class="bant"><div class="orta">
<img src="{kod}-ikon.png" alt="" width="72" height="72">
<h1>{baslik}</h1>
<p class="tarih">{tarih}</p>
<nav class="sekme">{sekme}</nav>
</div></div>
<div class="metin"><div class="orta">
{metin_.strip()}
</div></div>
</section>
"""
        baslik = diller["en"][1]
        (KOK / f"{kod}-{ad}.html").write_text(f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{baslik}</title>
<meta name="theme-color" content="#133B45">
<link rel="icon" href="marka/simge.svg" type="image/svg+xml">
<!-- araclar/site.py üretir, elle değiştirme. Metin: araclar/kaynak/{kod}-{ad}.html, tasarım: belge.css -->
<link rel="stylesheet" href="belge.css">
<style>:root {{ --zemin: {o["renk"]}; --yazi: {"#fff" if koyu else "#12262c"}; }}</style>
<script>document.documentElement.dataset.dil = "";</script>
</head>
<body>
<header class="ust"><div class="orta">
<a href="./" data-ana><img src="marka/simge.svg" alt="Nivtras Studio" width="38" height="38"><span>Home</span></a>
<select id="dil" aria-label="Language">{secenek}</select>
</div></header>
<main>{govde}</main>
<footer><div class="orta">
<a href="./" data-ana><span>Home</span></a>
<a href="mailto:Altun.Canmert@outlook.com">Altun.Canmert@outlook.com</a>
</div></footer>
<script src="belge.js"></script>
</body>
</html>
""", encoding="utf8", newline="\n")
        duz = lambda x: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r'(?s)<nav class="sekme">.*?</nav>', "", x)))).strip()
        cikan = dict(re.findall(r'(?s)<section id="(\w+)"[^>]*>(.*?)</section>', (KOK / f"{kod}-{ad}.html").read_text(encoding="utf8")))
        assert all(duz(cikan[d]) == duz("<p>".join(diller[d][1:])) for d in diller), f"{kod}-{ad}: metin kaynakla aynı değil"


def yenile(o, eski, eksik):
    m, kod = KOK.parent / o["depo"] / "docs" / "magaza", o["kod"]
    v = {"kod": kod, "renk": o["renk"], "koyu": koyu_mu(o["renk"]), "metin": eski.get("metin", {}), "ekran": eski.get("ekran", {}),
         "play": o["paket"] if o["durum"] == "yayinda" else ""}
    if not m.is_dir():
        eksik.append(f"{kod}: {m} yok, eski hali kaldı")
        return v
    if (m / "ikon_512.png").exists():
        Image.open(m / "ikon_512.png").convert("RGB").resize((192, 192), Image.LANCZOS).save(KOK / f"{kod}-ikon.png", optimize=True)
    for ad in ("gizlilik", "sartlar"):
        kaynak, hedef = m / f"{ad}.html", KOK / f"{kod}-{ad}.html"
        if kaynak.exists():
            KAYNAK.mkdir(exist_ok=True)
            (KAYNAK / hedef.name).write_bytes(kaynak.read_bytes().replace(b"\r\n", b"\n"))
        if not (KAYNAK / hedef.name).exists():
            eksik.append(f"{kod}: {ad}.html yok")
        elif "{{" in (KAYNAK / hedef.name).read_text(encoding="utf8"):
            eksik.append(f"{hedef.name}: doldurulmamış alan var")
    klasor = KOK / "ekran" / kod
    klasor.mkdir(parents=True, exist_ok=True)
    for dil in DILLER:
        if (y := m / f"metin_{dil}.md").exists():
            v["metin"][dil] = metin(y)
        else:
            eksik.append(f"{kod}: metin_{dil}.md yok (sitede İngilizcesi görünür)")
        e = ekranlar(m, dil)
        if e:
            v["ekran"][dil] = min(3, len(e))
            for i, n in enumerate(o["ekran"][:3], 1):
                Image.open(e[min(n, len(e)) - 1]).convert("RGB").resize((450, 800), Image.LANCZOS).save(klasor / f"{dil}-{i}.webp", quality=80, method=6)
        else:
            eksik.append(f"{kod}: {dil} ekran görüntüsü yok")
    return v


def main(a):
    liste = json.loads(LISTE.read_text(encoding="utf8"))
    if a[:1] == ["ekle"]:
        depo = a[1]
        kod = a[2] if len(a) > 2 else re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "-", depo).lower()
        if any(o["kod"] == kod for o in liste):
            sys.exit(f"{kod} zaten var")
        d = KOK.parent / depo
        ayar = next(iter(d.glob("export_presets.cfg")), None) or next(iter(d.glob("*/export_presets.cfg")), None)
        paketler = re.findall(r'package/unique_name="([^"]+)"', ayar.read_text(encoding="utf8")) if ayar else []
        ikon = d / "docs/magaza/ikon_512.png"
        if not (d / "docs/magaza/metin_en.md").exists() or not ikon.exists():
            sys.exit(f"Önce oyunun mağaza dosyaları hazırlanmalı: {d / 'docs/magaza'} (metin_en.md, ikon_512.png)")
        liste.insert(0, {"kod": kod, "depo": depo, "paket": min(paketler, key=len, default=""), "durum": "yakinda", "renk": ana_renk(ikon), "ekran": [1, 2, 3]})
    elif a[:1] == ["yayinda"]:
        o = next((o for o in liste if o["kod"] == a[1]), None) or sys.exit(f"{a[1]} listede yok")
        if not o["paket"]:
            sys.exit("oyunlar.json içinde paket adı boş")
        o["durum"] = "yayinda"
    elif a:
        sys.exit(__doc__)
    eski = {}
    if VERI.exists():
        eski = {o["kod"]: o for o in json.loads(VERI.read_text(encoding="utf8").split("=", 1)[1].rstrip().rstrip(";"))}
    eksik = []
    veri = [yenile(o, eski.get(o["kod"], {}), eksik) for o in liste]
    for o, v in zip(liste, veri):
        belgeler(o, v["koyu"], eksik)
    LISTE.write_text("[\n" + ",\n".join("  " + json.dumps(o, ensure_ascii=False) for o in liste) + "\n]\n", encoding="utf8", newline="\n")
    VERI.write_text("// araclar/site.py üretir, elle değiştirme.\nwindow.OYUNLAR = " + json.dumps(veri, ensure_ascii=False, indent=1) + ";\n", encoding="utf8", newline="\n")
    # JavaScript kapalıyken de politikalara ulaşılsın
    bag = "".join(f'\n  <p>{v["metin"].get("en", [v["kod"]])[0]}: <a href="{v["kod"]}-gizlilik.html">Privacy policy</a>, <a href="{v["kod"]}-sartlar.html">Terms of service</a></p>' for v in veri)
    ana = KOK / "index.html"
    ana.write_text(re.sub(r"(?s)<noscript>.*?</noscript>", lambda _: f"<noscript>{bag}\n</noscript>", ana.read_text(encoding="utf8")), encoding="utf8", newline="\n")
    print("Güncellendi:", ", ".join(v["kod"] for v in veri))
    print("\n".join("EKSİK  " + e for e in eksik) or "Eksik yok")


main(sys.argv[1:])
