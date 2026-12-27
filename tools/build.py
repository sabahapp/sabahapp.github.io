"""Writes index.html (Turkish), one folder per other language, and the QR code from the texts below.

    pip install segno
    python tools/build.py

If the site's address changes, change SITE and run again.
"""
import hashlib
import json
import re
from pathlib import Path
import segno

SITE = "https://sabahapp.github.io"
APPLE = "https://apps.apple.com/app/id6842668127"
PLAY = "https://play.google.com/store/apps/details?id=com.metin.sabah"
ANDROID_LEGAL = "https://sabahapp.github.io/sabah-docs"
IOS_LEGAL = "https://asafwithc.github.io/sabah-docs"
ROOT = Path(__file__).resolve().parent.parent

TR = dict(
    lang="tr", name="Türkçe", dir="ltr", base="", path="/",
    try_it="Dokun ve dene, telefon çalışıyor.",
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
    lang="en", name="English", dir="ltr", base="../", path="/en/",
    try_it="Tap and try it: the phone works.",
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

AR = dict(
    lang="ar", name="العربية", dir="rtl", base="../", path="/ar/",
    try_it="اضغط وجرّب، الهاتف يعمل.",
    title="Sabah: مواقيت الصلاة والقبلة",
    desc="مواقيت الصلاة والقبلة وآية كل يوم على هاتفك. تحميل مجاني على iPhone و Android.",
    h1="مواقيت الصلاة والآيات معك دائمًا",
    lead="اعرف موعد الصلاة التالية، واعثر على القبلة، واقرأ آية كل يوم. تحميل مجاني على iPhone و Android.",
    get="تحميل", apple_alt="تحميل من App Store", play_alt="احصل عليه من Google Play",
    apple_badge="apple-en.svg", play_badge="play-ar.png",
    has_apple="على App Store لأجهزة iPhone", has_play="على Google Play لأجهزة Android",
    qr_alt="رمز QR يفتح صفحة تحميل Sabah", qr="امسح الرمز بكاميرا هاتفك ليفتح المتجر المناسب.",
    shot_home="شاشة المواقيت: الصلاة التالية ومواقيت اليوم الستة",
    statement="يعرض مواقيت الصلاة في مكانك، ويخبرك كم بقي على الصلاة التالية، ويذكّرك بالصلوات التي تختارها.",
    cal_h="علّم صلاتك وشاهد شهرك", cal_p="علّم الصلاة التي أدّيتها بلمسة واحدة. اضغط على أي يوم في التقويم لترى صلواته. وعلى Android يحسب أيضًا ما بقي عليك من قضاء.",
    shot_cal="شاشة التقويم لشهر ديسمبر 2026 مع الأيام المكتملة وأيام القضاء",
    wid_h="المواقيت على شاشتك الرئيسية", wid_p="شاهد الصلاة التالية والوقت المتبقي دون فتح التطبيق. اختر من بين ثلاثة تخطيطات وثلاثة ألوان.",
    shot_wid="أداة مسار الشمس مع الصلاة التالية ومواقيت اليوم",
    qib_h="أين القبلة؟", qib_p="أمسك هاتفك أفقيًا ودُر حتى يشير السهم الذهبي إلى الأعلى. وسترى أيضًا المسافة إلى الكعبة.",
    shot_qib="شاشة القبلة: بوصلة بسهم ذهبي والمسافة إلى الكعبة",
    ver_h="آية كل يوم", ver_p="آيات مختارة تناسبك. احفظ ما تحبه منها وشاركه في بطاقة جميلة.",
    shot_ver="شاشة الآية: سورة النساء، الآية 103",
    end_h="حمّل Sabah على هاتفك",
    price="التطبيق مجاني. يضيف اشتراك Sabah Premium الأدوات وإشعارات الآيات على iPhone، وميزات الآيات على Android.",
    privacy="سياسة الخصوصية", terms="شروط الاستخدام", contact="التواصل",
    marks="App Store علامة تجارية لشركة Apple Inc.، وGoogle Play وشعار Google Play علامتان تجاريتان لشركة Google LLC.",
)
BS = dict(
    lang="bs", name="Bosanski", dir="ltr", base="../", path="/bs/",
    try_it="Dodirni i isprobaj, telefon radi.",
    title="Sabah: Vaktovi i kibla",
    desc="Vaktovi, kibla i ajet za svaki dan na tvom telefonu. Besplatno preuzmi za iPhone i Android.",
    h1="Vaktovi i ajeti uvijek uz tebe",
    lead="Vidi sljedeći namaz, pronađi kiblu i pročitaj ajet svaki dan. Besplatno preuzmi za iPhone i Android.",
    get="Preuzmi", apple_alt="Preuzmi s App Storea", play_alt="Nabavite na usluzi Google Play",
    apple_badge="apple-en.svg", play_badge="play-bs.png",
    has_apple="Za iPhone na App Storeu", has_play="Za Android na Google Playu",
    qr_alt="QR kod koji otvara stranicu za preuzimanje aplikacije Sabah", qr="Skeniraj kamerom telefona i otvorit će se prava prodavnica.",
    shot_home="Ekran s vaktovima: sljedeći namaz i šest vaktova tog dana",
    statement="Prikazuje vaktove za mjesto gdje se nalaziš, kaže koliko je ostalo do sljedećeg namaza i podsjeti te na namaze koje izabereš.",
    cal_h="Označi namaz, pogledaj svoj mjesec", cal_p="Klanjani namaz označi jednim dodirom. Dodirni dan u kalendaru i vidi namaze tog dana. Na Androidu broji i propuštene namaze.",
    shot_cal="Kalendar za decembar 2026. s potpunim danima i danima s propuštenim namazima",
    wid_h="Vaktovi na početnom ekranu", wid_p="Vidi sljedeći namaz i preostalo vrijeme bez otvaranja aplikacije. Izaberi jedan od tri rasporeda i tri boje.",
    shot_wid="Widget s putanjom sunca, sljedećim namazom i vaktovima tog dana",
    qib_h="Gdje je kibla?", qib_p="Drži telefon ravno i okreći se dok zlatna igla ne pokaže gore. Vidjet ćeš i koliko si daleko od Kabe.",
    shot_qib="Ekran s kiblom: kompas sa zlatnom iglom i udaljenost do Kabe",
    ver_h="Ajet za svaki dan", ver_p="Ajeti izabrani za tebe, na arapskom i s prijevodom. Sačuvaj one koje voliš i podijeli ih kao lijepu karticu.",
    shot_ver="Ekran s ajetom: En-Nisa 4:103 na arapskom i s prijevodom",
    end_h="Preuzmi Sabah na telefon",
    price="Aplikacija je besplatna. Pretplata Sabah Premium dodaje widgete i obavijesti s ajetima na iPhoneu, a funkcije s ajetima na Androidu.",
    privacy="Politika privatnosti", terms="Uslovi korištenja", contact="Kontakt",
    marks="App Store je zaštitni znak kompanije Apple Inc. Google Play i logotip Google Play zaštitni su znakovi kompanije Google LLC.",
)
ID = dict(
    lang="id", name="Indonesia", dir="ltr", base="../", path="/id/",
    try_it="Ketuk dan coba, ponselnya berfungsi.",
    title="Sabah: Jadwal Salat & Kiblat",
    desc="Jadwal salat, kiblat, dan ayat harian di ponselmu. Unduh gratis untuk iPhone dan Android.",
    h1="Jadwal salat dan ayat, selalu bersamamu",
    lead="Lihat salat berikutnya, temukan arah kiblat, dan baca satu ayat setiap hari. Unduh gratis untuk iPhone dan Android.",
    get="Unduh", apple_alt="Unduh di App Store", play_alt="Dapatkan di Google Play",
    apple_badge="apple-id.svg", play_badge="play-id.png",
    has_apple="Untuk iPhone di App Store", has_play="Untuk Android di Google Play",
    qr_alt="Kode QR yang membuka halaman unduhan Sabah", qr="Pindai dengan kamera ponselmu untuk membuka toko yang sesuai.",
    shot_home="Layar jadwal: salat berikutnya dan enam waktu hari itu",
    statement="Menampilkan jadwal salat di tempatmu, memberi tahu sisa waktu ke salat berikutnya, dan mengingatkanmu pada salat yang kamu pilih.",
    cal_h="Tandai salatmu, lihat bulanmu", cal_p="Tandai salat yang sudah kamu tunaikan dengan satu ketukan. Ketuk sebuah hari di kalender untuk melihat salat hari itu. Di Android, salat yang perlu diqada juga dihitung.",
    shot_cal="Layar kalender Desember 2026 dengan hari yang lengkap dan hari yang terlewat",
    wid_h="Jadwal salat di Layar Utama", wid_p="Lihat salat berikutnya dan sisa waktunya tanpa membuka aplikasi. Pilih dari tiga tata letak dan tiga warna.",
    shot_wid="Widget lintasan matahari dengan salat berikutnya dan enam waktu hari itu",
    qib_h="Ke mana arah kiblat?", qib_p="Pegang ponsel mendatar dan putar sampai jarum emas menunjuk ke atas. Kamu juga bisa melihat jarak ke Ka'bah.",
    shot_qib="Layar kiblat: kompas dengan jarum emas dan jarak ke Ka'bah",
    ver_h="Satu ayat setiap hari", ver_p="Ayat yang dipilih untukmu, dalam bahasa Arab beserta terjemahannya. Simpan yang kamu suka dan bagikan sebagai kartu.",
    shot_ver="Layar ayat: An-Nisaa 4:103 dalam bahasa Arab beserta terjemahannya",
    end_h="Pasang Sabah di ponselmu",
    price="Aplikasinya gratis. Langganan Sabah Premium menambahkan widget dan notifikasi ayat di iPhone, serta fitur ayat di Android.",
    privacy="Kebijakan privasi", terms="Ketentuan penggunaan", contact="Kontak",
    marks="App Store adalah merek dagang Apple Inc. Google Play dan logo Google Play adalah merek dagang Google LLC.",
)
PAGES = [TR, EN, AR, BS, ID]

# The sample shown in the phones: a person, a city, that city's times on 27 December 2026 (taken from
# the app) and the time the sample starts at. bearing/km: the Qibla from there.
CITIES = dict(
    tr=dict(person="Yusuf", name="Üsküdar", date="27 Ara Paz · 18 Recep 1448", now="13:30", bearing=152, km=2405,
            times="06:49 08:21 13:10 15:28 17:49 19:16"),
    en=dict(person="Adam", name="London", date="Sun, Dec 27 · 18 Rajab 1448", now="13:50", bearing=119, km=4792,
            times="06:02 07:59 12:06 13:45 16:04 17:47"),
    ar=dict(person="عمر", name="القاهرة", date="الأحد، 27 ديسمبر · 18 رجب 1448 هـ", now="15:45", bearing=136, km=1287,
            times="05:17 06:49 11:57 14:44 17:03 18:26"),
    bs=dict(person="Amina", name="Sarajevo", date="ned, 27. dec · 18. Redžeb 1448.", now="14:44", bearing=135, km=3180,
            times="05:35 07:13 11:52 14:01 16:22 17:48",
            # Browsers often don't know Bosnian dates, so these are written here.
            months=["Novembar", "Decembar", "Januar"], hijri=["Džumadel-uhra", "Redžeb"],
            days=["nedjelja", "ponedjeljak", "utorak", "srijeda", "četvrtak", "petak", "subota"]),
    id=dict(person="Aisyah", name="Jakarta", date="Min, 27 Des · 18 Rajab 1448 H", now="13:05", bearing=295, km=7920,
            times="04:16 05:35 11:57 15:23 18:12 19:27"),
)
# What only the page's phones say; everything else in them is the app's own text (tools/app_texts.py).
WEB = dict(
    tr=dict(mail="E-posta", copy="Kopyala", copied="Kopyalandı", note_h="Sabah'ı indir", note_p="Vakitler ve ayetler telefonunda olsun.", compass="Kendi kıblemi bul", drag="Kadranı çevir, altın ibreyi yukarı getir.", finding="Konumun ve pusula açılıyor…",
            live="Telefonunun pusulası çalışıyor. Konumun bize gönderilmez.", nolocation="Kıbleni bulmak için konum izni gerekiyor.",
            more_h="Devamı uygulamada", more_p="Sana göre seçilmiş ayetler için Sabah'ı indir.", sheet_h="Bu özellik uygulamada", sheet_p="Sabah'ı ücretsiz indir. Telefonunla okut:"),
    en=dict(mail="Email", copy="Copy", copied="Copied", note_h="Download Sabah", note_p="Prayer times and verses on your phone.", compass="Find my Qibla", drag="Turn the dial until the gold needle points up.", finding="Opening your location and compass…",
            live="Your phone's compass is on. Your location isn't sent to us.", nolocation="Your location is needed to find your Qibla.",
            more_h="More in the app", more_p="Download Sabah for verses chosen to suit you.", sheet_h="This one is in the app", sheet_p="Download Sabah for free. Scan with your phone:"),
    ar=dict(mail="البريد", copy="نسخ", copied="تم النسخ", note_h="حمّل Sabah", note_p="مواقيت الصلاة والآيات على هاتفك.", compass="اعثر على قبلتي", drag="أدِر البوصلة حتى يشير السهم الذهبي إلى الأعلى.", finding="جارٍ تشغيل الموقع والبوصلة…",
            live="بوصلة هاتفك تعمل. لا يُرسَل موقعك إلينا.", nolocation="نحتاج إلى إذن الموقع لتحديد قبلتك.",
            more_h="المزيد في التطبيق", more_p="حمّل Sabah لتصلك آيات مختارة تناسبك.", sheet_h="هذه الميزة في التطبيق", sheet_p="حمّل Sabah مجانًا. امسح الرمز بهاتفك:"),
    bs=dict(mail="E-pošta", copy="Kopiraj", copied="Kopirano", note_h="Preuzmi Sabah", note_p="Vaktovi i ajeti na tvom telefonu.", compass="Pronađi moju kiblu", drag="Okreći kompas dok zlatna igla ne pokaže gore.", finding="Uključujem lokaciju i kompas…",
            live="Kompas tvog telefona radi. Tvoja lokacija se ne šalje nama.", nolocation="Za tvoju kiblu potrebna je dozvola za lokaciju.",
            more_h="Više u aplikaciji", more_p="Preuzmi Sabah za ajete izabrane za tebe.", sheet_h="Ovo je u aplikaciji", sheet_p="Preuzmi Sabah besplatno. Skeniraj telefonom:"),
    id=dict(mail="Email", copy="Salin", copied="Tersalin", note_h="Unduh Sabah", note_p="Jadwal salat dan ayat di ponselmu.", compass="Temukan kiblatku", drag="Putar kompas sampai jarum emas menunjuk ke atas.", finding="Membuka lokasi dan kompas…",
            live="Kompas ponselmu aktif. Lokasimu tidak dikirim kepada kami.", nolocation="Izin lokasi diperlukan untuk menemukan kiblatmu.",
            more_h="Selengkapnya di aplikasi", more_p="Unduh Sabah untuk ayat yang dipilih untukmu.", sheet_h="Fitur ini ada di aplikasi", sheet_p="Unduh Sabah gratis. Pindai dengan ponselmu:"),
)
APP = json.loads((Path(__file__).parent / "app.json").read_text(encoding="utf-8"))


def versioned(name):
    """The file with a mark of its content, so browsers don't pair a new page with an old copy."""
    return f"{name}?v={hashlib.sha256((ROOT / 'assets' / name).read_bytes()).hexdigest()[:8]}"


def app_data(t):
    l = t["lang"]
    c = dict(CITIES[l])
    c["times"] = dict(zip(("fajr", "sunrise", "dhuhr", "asr", "maghrib", "isha"), c["times"].split()))
    verses = [v | {"text": re.sub(r"\[\d+\]", "", v["text"])} for v in APP[l]["verses"]]   # without footnote marks
    d = dict(lang=l, base=t["base"], t=APP[l]["t"], verses=verses, city=c, web=WEB[l], apple=APPLE, play=PLAY, link=f"{SITE}/indir",
             get=t["get"], qrAlt=t["qr_alt"], appleBadge=t["apple_badge"], playBadge=t["play_badge"], appleAlt=t["apple_alt"], playAlt=t["play_alt"])
    return json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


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


def picture(t, file, alt, lazy=True):
    return (f'<img src="{t["base"]}assets/{file}-{t["lang"]}.webp" alt="{alt}" width="720" height="1515"'
            + (' loading="lazy"' if lazy else "") + ">")


def demo(t):
    """The working phone (assets/app.js). Without JavaScript it shows a screenshot."""
    return (f'<div class="demo" id="demo"><div class="phone" data-app="times">{picture(t, "home", t["shot_home"], lazy=False)}</div>'
            f'<p>{t["try_it"]}</p></div>')


def phone(t, tab, file, alt):
    """A screenshot; a tap on it opens that screen in the working phone."""
    return f'<a class="phone" href="#demo" data-open="{tab}">{picture(t, file, alt)}</a>'


def art(t, name, lazy=True):
    a = f'{t["base"]}assets/{name}'
    return (f'<img class="art" src="{a}.webp" srcset="{a}.webp 1024w, {a}-2x.webp 1536w" '
            f'sizes="(max-width: 800px) 100vw, 1000px" alt=""' + (' loading="lazy"' if lazy else "") + ">")


def scene(t, key, painting, cls, content):
    return f'''
  <section class="scene {painting}{cls}">
    {art(t, painting)}
    <div class="wrap">
      <div class="text"><h2>{t[key + '_h']}</h2><p>{t[key + '_p']}</p></div>
      {content}
    </div>
  </section>'''


def languages(t):
    items = "".join(
        f'<a href="{t["base"]}{o["path"].lstrip("/") or "./"}" lang="{o["lang"]}" hreflang="{o["lang"]}"'
        + (' aria-current="page"' if o is t else "") + f'>{o["name"]}</a>' for o in PAGES)
    return ('<details class="langs"><summary><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" '
            'stroke-width="1.8" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c5 5 5 13 0 18M12 3c-5 5-5 13 0 18"/></svg>'
            f'<span lang="en">Language</span></summary><div>{items}</div></details>')


def page(t):
    b = t["base"]
    alternates = "\n".join(f'<link rel="alternate" hreflang="{o["lang"]}" href="{SITE}{o["path"]}">' for o in PAGES)
    widget = f'<img class="widget" src="{b}assets/widget-{t["lang"]}.webp" alt="{t["shot_wid"]}" width="589" height="283" loading="lazy">'
    return f'''<!DOCTYPE html>
<html lang="{t['lang']}" dir="{t['dir']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t['title'].replace("&", "&amp;")}</title>
<meta name="description" content="{t['desc']}">
<meta name="theme-color" content="#03110f">
<link rel="canonical" href="{SITE}{t['path']}">
{alternates}
<meta property="og:type" content="website">
<meta property="og:title" content="{t['title'].replace("&", "&amp;")}">
<meta property="og:description" content="{t['desc']}">
<meta property="og:url" content="{SITE}{t['path']}">
<meta property="og:image" content="{SITE}/assets/share-{t['lang']}.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="{b}assets/icon-64.png">
<link rel="apple-touch-icon" href="{b}assets/icon-180.png">
<link rel="preload" href="{b}assets/{'amiri' if t['lang'] == 'ar' else 'fraunces'}.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{b}assets/{versioned("style.css")}">
<link rel="stylesheet" href="{b}assets/{versioned("app.css")}">
<script src="{b}assets/{versioned("device.js")}"></script>
</head>
<body>
<header>
  <a class="brand" href="./">Sabah</a>
  <nav>{languages(t)}<a class="get" href="#indir" data-android="{PLAY}" data-ios="{APPLE}">{t['get']}</a></nav>
</header>
<main>
  <section class="scene hero">
    {art(t, "sunrise", lazy=False)}
    <div class="wrap">
      <div class="text">
      <h1>{t['h1']}</h1>
      <p>{t['lead']}</p>
      {stores(t)}
      {qr(t)}
      </div>
      {demo(t)}
    </div>
  </section>
  <p class="statement">{t['statement']}</p>{scene(t, "cal", "courtyard", " flip", phone(t, "calendar", "calendar", t['shot_cal']))}{scene(t, "wid", "minarets", "", widget)}{scene(t, "qib", "desert", " flip", phone(t, "qibla", "qibla", t['shot_qib']))}{scene(t, "ver", "window", "", phone(t, "ayah", "verse", t['shot_ver']))}
  <section class="end" id="indir">
    <h2>{t['end_h']}</h2>
    {stores(t)}
    {qr(t)}
    <p class="price">{t['price']}</p>
  </section>
</main>
<footer>
  <p>{t['privacy']}: <a href="{IOS_LEGAL}/privacy_policy.html?lang={t['lang']}">iPhone</a> <a href="{ANDROID_LEGAL}/privacy_policy.html?lang={t['lang']}">Android</a></p>
  <p>{t['terms']}: <a href="{IOS_LEGAL}/terms_of_use.html?lang={t['lang']}">iPhone</a> <a href="{ANDROID_LEGAL}/terms_of_use.html?lang={t['lang']}">Android</a></p>
  <p>{t['contact']}: <a href="mailto:sabah.app.info@gmail.com">sabah.app.info@gmail.com</a></p>
  <p class="marks">{t['marks']}</p>
</footer>
<script id="app-data" type="application/json">{app_data(t)}</script>
<script src="{b}assets/{versioned("page.js")}"></script>
<script src="{b}assets/{versioned("app.js")}"></script>
</body>
</html>
'''


for t in PAGES:
    folder = ROOT / t["path"].strip("/")
    folder.mkdir(exist_ok=True)
    (folder / "index.html").write_text(page(t), encoding="utf-8", newline="\n")
code = segno.make(f"{SITE}/indir/", error="m", micro=False)
code.save(str(ROOT / "assets/qr.svg"), border=3, dark="#03110f", light="#fff8e8", scale=8)
code.save(str(ROOT / "assets/qr.png"), border=4, dark="#03110f", light="#ffffff", scale=32)
print("ok", code.designator)
