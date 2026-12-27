# sabahapp.github.io

Sabah's website: https://sabahapp.github.io (Turkish), with English, Arabic, Bosnian and Indonesian under `/en/`, `/ar/`, `/bs/` and `/id/`.

- **https://sabahapp.github.io/indir** is the one link to share. It opens the App Store on an iPhone, Google Play on Android, and the site on a computer. `assets/qr.svg` and `assets/qr.png` (for print) hold the same link.
- Change the texts in `tools/build.py`, then run `pip install segno` and `python tools/build.py`. Do not edit the `index.html` files of the languages by hand (`indir/index.html` is the exception).
- The first phone on the page is a small working copy of the app: `assets/app.js`, `assets/app.css`. Its texts come from the app: `python tools/app_texts.py <sabah_app folder>`, then build. `assets/wmm.js` is the magnetic model for the Qibla compass; it is valid until the end of 2029.
- The store links are also in `indir/index.html`.
