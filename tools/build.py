"""Writes index.html (Turkish), en/index.html and the QR code from the texts below.

    pip install segno
    python tools/build.py

If the site's address changes, change SITE and run again.
"""
from pathlib import Path
import segno

SITE = "https://sabahapp.github.io"
APPLE = "https://apps.apple.com/app/id6842668127"
PLAY = "https://play.google.com/store/apps/details?id=com.metin.sabah"
ANDROID_LEGAL = "https://sabahapp.github.io/sabah-docs"
IOS_LEGAL = "https://asafwithc.github.io/sabah-docs"
ROOT = Path(__file__).resolve().parent.parent

TR = dict(
    lang="tr", base="", path="/", other_href="en/", other="English", other_lang="en",
    title="Sabah: Namaz Vakti ve Kıble",
    desc="Namaz vakitleri, kıble ve günün ayeti telefonunda. iPhone ve Android için ücretsiz indir.",
    h1="Namaz vakitleri ve ayetler hep yanında",
    lead="Sıradaki vakti gör, kıbleyi bul, her gün bir ayet oku. iPhone ve Android için ücretsiz indir.",
    get="İndir", apple_alt="App Store'dan indirin", play_alt="Google Play'den indirin",
    apple_badge="apple-tr.svg", play_badge="play-tr.png",
    has_apple="iPhone için App Store'da", has_play="Android için Google Play'de",
    qr_alt="Sabah'ı indirme sayfasını açan QR kod", qr="Telefonunun kamerasıyla okut, doğru mağaza açılsın.",
    shot_home="Vakitler ekranı: sıradaki vakit ikindi, altında günün altı vakti",
    statement="Bulunduğun yerin vakitlerini gösterir, sıradakine ne kadar kaldığını söyler, istediğin vakitlerde sana haber verir.",
    cal_h="Kıldığını işaretle, ayını gör", cal_p="Kıldığın namazı tek dokunuşla işaretle. Takvimde bir güne dokun, o günün vakitleri açılsın. Android'de kazaya kalanları da sayar.",
    shot_cal="Takvim ekranı: Aralık 2026, tamamlanan ve kazası olan günler",
    wid_h="Vakitler ana ekranında", wid_p="Sıradaki vakti ve kalan süreyi uygulamayı açmadan gör. Üç düzenden ve üç renkten sana uyanı seç.",
    shot_wid="Güneş yolu widget'ı: ikindi 15:28, günün altı vakti",
    qib_h="Kıble ne tarafta?", qib_p="Telefonunu düz tut, altın ibre yukarıyı gösterene kadar dön. Kâbe'ye uzaklığını da görürsün.",
    shot_qib="Kıble ekranı: altın ibreli pusula ve Kâbe'ye uzaklık",
    ver_h="Her gün bir ayet", ver_p="Arapçası ve mealiyle, sana uygun seçilmiş ayetler. Sevdiklerini kaydet, güzel bir kart olarak paylaş.",
    shot_ver="Ayet ekranı: Nisâ suresi 103. ayet, Arapçası ve meali",
    end_h="Sabah'ı telefonuna indir",
    price="Uygulama ücretsiz. Sabah Premium aboneliği iPhone'da widget'ları ve ayet bildirimlerini, Android'de ayet özelliklerini açar.",
    privacy="Gizlilik politikası", terms="Kullanım koşulları", contact="İletişim",
    marks="App Store, Apple Inc.'in; Google Play ve Google Play logosu, Google LLC'nin ticari markasıdır.",
)
EN = dict(
    lang="en", base="../", path="/en/", other_href="../", other="Türkçe", other_lang="tr",
    title="Sabah: Prayer Times & Qibla",
    desc="Prayer times, the Qibla and a daily verse on your phone. Free to download for iPhone and Android.",
    h1="Prayer times and verses, always with you",
    lead="See the next prayer, find the Qibla and read a verse every day. Free to download for iPhone and Android.",
    get="Download", apple_alt="Download on the App Store", play_alt="Get it on Google Play",
    apple_badge="apple-en.svg", play_badge="play-en.png",
    has_apple="On the App Store for iPhone", has_play="On Google Play for Android",
    qr_alt="QR code that opens the Sabah download page", qr="Scan with your phone's camera to open the right store.",
    shot_home="Prayer times screen, with the next prayer and the day's six times",
    statement="It shows the times for where you are, tells you how long until the next one, and reminds you at the prayers you choose.",
    cal_h="Mark each prayer, see your month", cal_p="Mark a prayer with one tap. Tap a day in the calendar to open that day's prayers. On Android it also counts the ones you still have to make up.",
    shot_cal="Calendar screen for December 2026, with completed days and days with missed prayers",
    wid_h="Prayer times on your Home Screen", wid_p="See the next prayer and the time left without opening the app. Pick from three layouts and three colours.",
    shot_wid="Sun path widget with the next prayer and the day's six times",
    qib_h="Which way is the Qibla?", qib_p="Hold your phone flat and turn until the gold needle points up. You also see how far you are from the Kaaba.",
    shot_qib="Qibla screen with a gold compass needle and the distance to the Kaaba",
    ver_h="A verse every day", ver_p="Verses chosen to suit you, in Arabic with a translation. Save the ones you love and share them as a card.",
    shot_ver="Verse screen: Quran 4:103 in Arabic with a translation",
    end_h="Get Sabah on your phone",
    price="The app is free. A Sabah Premium subscription adds widgets and verse notifications on iPhone, and the verse features on Android.",
    privacy="Privacy policy", terms="Terms of use", contact="Contact",
    marks="App Store is a trademark of Apple Inc. Google Play and the Google Play logo are trademarks of Google LLC.",
)


def stores(t):
    return f'''<div class="stores">
        <a class="apple" href="{APPLE}"><img src="{t['base']}assets/{t['apple_badge']}" alt="{t['apple_alt']}" height="48"></a>
        <a class="play" href="{PLAY}"><img src="{t['base']}assets/{t['play_badge']}" alt="{t['play_alt']}" height="48"></a>
        <a class="also also-play" href="{PLAY}">{t['has_play']}</a>
        <a class="also also-apple" href="{APPLE}">{t['has_apple']}</a>
      </div>'''


def qr(t):
    return f'''<div class="qr">
        <img src="{t['base']}assets/qr.svg" alt="{t['qr_alt']}" width="132" height="132">
        <p>{t['qr']}</p>
      </div>'''


def phone(t, file, alt, lazy=True):
    return (f'<img class="phone" src="{t["base"]}assets/{file}-{t["lang"]}.webp" alt="{alt}" width="720" height="1515"'
            + (' loading="lazy"' if lazy else "") + ">")


def scene(t, key, cls, art):
    return f'''
  <section class="scene {cls}">
    <div class="wrap">
      <div class="text"><h2>{t[key + '_h']}</h2><p>{t[key + '_p']}</p></div>
      {art}
    </div>
  </section>'''


def page(t):
    b = t["base"]
    widget = f'<img class="widget" src="{b}assets/widget-{t["lang"]}.webp" alt="{t["shot_wid"]}" width="589" height="283" loading="lazy">'
    return f'''<!DOCTYPE html>
<html lang="{t['lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t['title'].replace("&", "&amp;")}</title>
<meta name="description" content="{t['desc']}">
<meta name="theme-color" content="#03110f">
<link rel="canonical" href="{SITE}{t['path']}">
<link rel="alternate" hreflang="tr" href="{SITE}/">
<link rel="alternate" hreflang="en" href="{SITE}/en/">
<meta property="og:type" content="website">
<meta property="og:title" content="{t['title'].replace("&", "&amp;")}">
<meta property="og:description" content="{t['desc']}">
<meta property="og:url" content="{SITE}{t['path']}">
<meta property="og:image" content="{SITE}/assets/share-{t['lang']}.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="{b}assets/icon-64.png">
<link rel="apple-touch-icon" href="{b}assets/icon-180.png">
<link rel="preload" href="{b}assets/fraunces.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{b}assets/style.css">
<script src="{b}assets/device.js"></script>
</head>
<body>
<header>
  <a class="brand" href="./">Sabah</a>
  <nav><a href="{t['other_href']}" lang="{t['other_lang']}" hreflang="{t['other_lang']}">{t['other']}</a><a class="get" href="#indir">{t['get']}</a></nav>
</header>
<main>
  <section class="scene hero">
    <div class="wrap">
      <div class="text">
      <h1>{t['h1']}</h1>
      <p>{t['lead']}</p>
      {stores(t)}
      {qr(t)}
      </div>
      {phone(t, "home", t['shot_home'], lazy=False)}
    </div>
  </section>
  <p class="statement">{t['statement']}</p>{scene(t, "cal", "courtyard flip", phone(t, "calendar", t['shot_cal']))}{scene(t, "wid", "minarets", widget)}{scene(t, "qib", "desert flip", phone(t, "qibla", t['shot_qib']))}{scene(t, "ver", "window", phone(t, "verse", t['shot_ver']))}
  <section class="end" id="indir">
    <h2>{t['end_h']}</h2>
    {stores(t)}
    {qr(t)}
    <p class="price">{t['price']}</p>
  </section>
</main>
<footer>
  <p>{t['privacy']}: <a href="{IOS_LEGAL}/privacy_policy.html">iPhone</a> <a href="{ANDROID_LEGAL}/privacy_policy.html">Android</a></p>
  <p>{t['terms']}: <a href="{IOS_LEGAL}/terms_of_use.html">iPhone</a> <a href="{ANDROID_LEGAL}/terms_of_use.html">Android</a></p>
  <p>{t['contact']}: <a href="mailto:sabah.app.info@gmail.com">sabah.app.info@gmail.com</a></p>
  <p class="marks">{t['marks']}</p>
</footer>
</body>
</html>
'''


(ROOT / "index.html").write_text(page(TR), encoding="utf-8", newline="\n")
(ROOT / "en").mkdir(exist_ok=True)
(ROOT / "en/index.html").write_text(page(EN), encoding="utf-8", newline="\n")
code = segno.make(f"{SITE}/indir/", error="m", micro=False)
code.save(str(ROOT / "assets/qr.svg"), border=3, dark="#03110f", light="#fff8e8", scale=8)
code.save(str(ROOT / "assets/qr.png"), border=4, dark="#03110f", light="#ffffff", scale=32)
print("ok", code.designator)
