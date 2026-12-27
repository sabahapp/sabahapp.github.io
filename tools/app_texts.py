"""Takes the texts the phone on the page shows from the app itself, so both say the same.

    python tools/app_texts.py <path to the sabah_app repo>

Writes tools/app.json, which tools/build.py reads.
"""
import json
import sys
from pathlib import Path

APP = Path(sys.argv[1])
LANGS = {"tr": "tr", "en": "en", "ar": None, "bs": "bs", "id": "idn"}   # the verses' field; Arabic has no translation
VERSES = [(4, 103), (13, 28), (94, 6)]
KEYS = """home.tab.ayah home.tab.times home.tab.calendar home.tab.qibla home.tab.settings home.greetingNamed
prayer.nextPrayer prayer.fajr prayer.sunrise prayer.dhuhr prayer.asr prayer.maghrib prayer.isha
prayer.fajr.short prayer.sunrise.short prayer.dhuhr.short prayer.asr.short prayer.maghrib.short prayer.isha.short
common.in common.duration.hm common.duration.m common.duration.now common.close
android.tracker.hint android.tracker.accepted tracker.markLabel tracker.unmarkLabel alerts.toggleLabel
android.calendar.title android.ramadan.until android.kaza.button
android.calendar.owedMonth android.calendar.noneOwedMonth android.calendar.legendOwed android.calendar.legendKept
android.calendar.legendToday android.calendar.tapDay android.calendar.verse android.calendar.verseRef
android.calendar.todayHint android.calendar.dayOwed android.calendar.dayKept android.calendar.owedOne
android.calendar.madeUp android.calendar.makeUp android.calendar.undo
calendar.prev calendar.next calendar.open feed.collections feed.dua ayah.share ayah.save ayah.unsave ayah.keepReading ayah.swipe
qibla.title qibla.subtitle qibla.degrees qibla.north qibla.aligned qibla.noCompass qibla.distance
widgets.title android.widget.kind.prayer android.widget.kind.verse android.widget.add
widgetStyle.layoutTitle widgetStyle.layout.next widgetStyle.layout.day widgetStyle.layout.arc
widgetStyle.themeTitle widgetStyle.theme.night widgetStyle.theme.emerald widgetStyle.theme.ivory""".split()


def flat(o, p=""):
    for k, v in o.items():
        key = f"{p}.{k}" if p else k
        if isinstance(v, dict):
            yield from flat(v, key)
        else:
            yield key, v


def read(path):
    return json.loads((APP / path).read_text(encoding="utf-8"))


surahs = {s["n"]: s for s in read("Shared/Content/surahs.json")}
verses = {(v["surah"], v["ayah"]): v for v in read("Shared/Content/verses.json")["verses"]}
out = {}
for lang, field in LANGS.items():
    t = dict(flat(read(f"Shared/Localization/{lang}.json"))) | dict(flat(read(f"android/app/src/main/assets/android-l10n/{lang}.json")))
    missing = [k for k in KEYS if k not in t]
    if missing:
        sys.exit(f"{lang}: not in the app any more: {missing}")
    out[lang] = {
        "t": {k.removeprefix("android."): t[k] for k in KEYS},
        "verses": [{"ar": verses[v]["arabic"], "text": verses[v][field] if field else "",
                    "ref": f"{surahs[v[0]].get(lang, surahs[v[0]]['en'])} {v[0]}:{v[1]}" if field
                    else f"{surahs[v[0]]['ar']}: {v[1]}"} for v in VERSES],
    }
(Path(__file__).parent / "app.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
print("ok")
