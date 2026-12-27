// The phone on the page: a small working copy of Sabah with sample data. Texts and verses come from
// the app (tools/app_texts.py); what the page can't do itself leads to the store.
(function () {
  "use strict";
  var D = JSON.parse(document.getElementById("app-data").textContent), T = D.t, C = D.city, W = D.web, BASE = D.base;
  var RTL = document.documentElement.dir === "rtl", html = document.documentElement.classList;
  var DEVICE = html.contains("android") ? "android" : html.contains("ios") ? "ios" : "";
  var STORE = { android: D.play, ios: D.apple };
  var IDS = ["fajr", "sunrise", "dhuhr", "asr", "maghrib", "isha"], PRAYERS = IDS.filter(function (p) { return p !== "sunrise"; });
  var YEAR = 2026, MONTH = 11, TODAY = 27;                 // the sample day: 27 December 2026
  var loaded = Date.now();

  // ---- helpers
  function t(k, v) { return T[k].replace(/\{(\w+)\}/g, function (_, n) { return v && n in v ? v[n] : ""; }); }
  function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/"/g, "&quot;"); }
  function mins(s) { return +s.slice(0, 2) * 60 + +s.slice(3); }
  function now() { return (mins(C.now) + Math.floor((Date.now() - loaded) / 60000)) % 1440; }
  function clock(m) { return String(Math.floor(m / 60)).padStart(2, "0") + ":" + String(m % 60).padStart(2, "0"); }
  function lasting(m) { return m >= 60 ? t("common.duration.hm", { h: Math.floor(m / 60), m: m % 60 }) : m ? t("common.duration.m", { m: m }) : t("common.duration.now"); }
  function date(day, month) { return new Date(YEAR, MONTH + (month || 0), day, 12); }
  function fmt(d, o) {
    if (C.months) {   // a language the browser may not know
      var m = C.months[(d.getMonth() + 2) % 12], w = C.days[d.getDay()];
      if (o.weekday === "narrow") return w[0];
      if (o.weekday === "short") return w.slice(0, 3);
      return o.day ? (o.weekday ? w + ", " : "") + d.getDate() + ". " + m.toLowerCase() + (o.year ? " " + d.getFullYear() + "." : "") : m + " " + d.getFullYear();
    }
    return new Intl.DateTimeFormat(D.lang + (RTL ? "-u-nu-latn" : ""), o).format(d);
  }
  function upper(s) { return s.toLocaleUpperCase(D.lang); }
  function hijri(d) {
    try {
      var x = {};
      new Intl.DateTimeFormat(D.lang + "-u-ca-islamic-umalqura-nu-latn", { day: "numeric", month: "long", year: "numeric" }).formatToParts(d).forEach(function (q) { x[q.type] = q.value; });
      return C.hijri ? +x.day + ". " + C.hijri[d.getDate() < 10 ? 0 : 1] + " " + x.year + "." : +x.day + " " + x.month + " " + x.year;
    } catch (e) { return ""; }
  }

  // ---- what's marked
  var log = {}, made = {}, liked = {}, bells = { sunrise: false }, widget = { kind: "prayer", layout: "arc", theme: "night" };
  for (var d = 1; d < TODAY; d++) log[d] = PRAYERS.slice();
  log[4].splice(0, 1); log[9].splice(2, 1); log[17].splice(4, 1);
  log[TODAY] = PRAYERS.filter(function (p) { return mins(C.times[p]) <= mins(C.now); });

  function mark(day, p) {
    if (log[day].indexOf(p) >= 0) return "done";
    if ((made[day] || []).indexOf(p) >= 0) return "made";
    if (day === TODAY) return mins(C.times[p]) > now() ? "upcoming" : "open";
    return "owed";
  }
  function owedOn(day) { return PRAYERS.filter(function (p) { return mark(day, p) === "owed"; }).length; }
  function owedMonth() { var n = 0; for (var d = 1; d < TODAY; d++) n += owedOn(d); return n; }
  function streak() {
    var n = log[TODAY].length === 5 ? 1 : 0;
    for (var d = TODAY - 1; d > 0 && log[d].length === 5; d--) n++;
    return n;
  }
  function toggle(day, p) {
    var i = log[day].indexOf(p);
    if (i >= 0) log[day].splice(i, 1);
    else { log[day].push(p); made[day] = (made[day] || []).filter(function (q) { return q !== p; }); }
    return i < 0;
  }

  // ---- icons (24 x 24, drawn with lines)
  var I = {
    ayah: '<path d="M12 6.5C10 5 6.5 4.5 3 5v13c3.5-.5 7 0 9 1.5 2-1.5 5.5-2 9-1.5V5c-3.5-.5-7 0-9 1.5zM12 6.5v13"/>',
    times: '<circle cx="12" cy="12" r="8.5"/><path d="M12 7v5l3.5 2"/>',
    calendar: '<rect x="4" y="5" width="16" height="15" rx="2"/><path d="M4 9.5h16M8 3v4M16 3v4M8 13.5h.01M12 13.5h.01M16 13.5h.01M8 16.5h.01M12 16.5h.01"/>',
    qibla: '<circle cx="12" cy="12" r="8.5"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/>',
    settings: '<circle cx="12" cy="12" r="3"/><path d="M12 3.5v2.5M12 18v2.5M3.5 12H6M18 12h2.5M6 6l1.800 1.800M16.200 16.200L18 18M18 6l-1.800 1.800M7.800 16.200L6 18"/>',
    bell: '<path fill="currentColor" d="M12 4a5 5 0 0 0-5 5v4l-1.5 2.5v1h13v-1L17 13V9a5 5 0 0 0-5-5zM10.5 19h3"/>',
    belloff: '<path d="M7 10v3l-1.5 2.5v1H17M17 13V9a5 5 0 0 0-8-4M10.5 19h3M4 4l16 16"/>',
    check: '<path d="M6.5 12.5l3.5 3.5 7.5-8"/>', close: '<path d="M6 6l12 12M18 6L6 18"/>',
    left: '<path d="M14.5 6l-6 6 6 6"/>', right: '<path d="M9.5 6l6 6-6 6"/>', up: '<path d="M6 15l6-6 6 6"/>',
    heart: '<path d="M12 20C5 15 3.5 12 3.5 9A4.5 4.5 0 0 1 12 7a4.5 4.5 0 0 1 8.5 2c0 3-1.5 6-8.5 11z"/>',
    share: '<path d="M12 15V3.5M8 7l4-4 4 4M7.5 11H5v10h14V11h-2.5"/>',
    grid: '<path d="M4.5 4.5h6v6h-6zM13.5 4.5h6v6h-6zM4.5 13.5h6v6h-6zM13.5 13.5h6v6h-6z"/>',
    hands: '<path d="M11 20V9.5L8.5 5 7 11l-3 3 2 6zM13 20V9.5L15.5 5l1.5 6 3 3-2 6z"/>',
    pin: '<path fill="currentColor" d="M12 21s6-6 6-11a6 6 0 1 0-12 0c0 5 6 11 6 11z"/><circle cx="12" cy="10" r="2" fill="#03110f" stroke="none"/>'
  };
  var MARK = "M-3,349 L-3,168 C-3,102 60,58 148,-5 C236,58 299,102 299,168 L299,349 L245,349 L245,331 L227,331 L227,313 L219,313 L219,278 C219,252 178,250 156,228 Q150,222 148,218 Q146,222 140,228 C118,250 77,252 77,278 L77,313 L69,313 L69,331 L51,331 L51,349 Z M137.95,102.13 A49.6,49.6 0 1,0 185.86,173.98 A60,60 0 1,1 137.95,102.13 Z";   // the app's notification icon
  function icon(n, s) { return '<svg viewBox="0 0 24 24" width="' + (s || 22) + '" height="' + (s || 22) + '" aria-hidden="true">' + I[n] + "</svg>"; }
  function btn(act, cls, inner, label, more) {
    return '<button type="button" data-act="' + act + '" class="' + cls + '"' + (label ? ' aria-label="' + esc(label) + '"' : "") + (more || "") + ">" + inner + "</button>";
  }
  function circle(state) { return '<span class="ck ' + state + '">' + (state === "done" || state === "made" ? icon("check", 16) : "") + "</span>"; }

  // ---- screens
  function next() {
    var n = now();
    for (var i = 0; i < 6; i++) if (mins(C.times[IDS[i]]) > n) return { id: IDS[i], left: mins(C.times[IDS[i]]) - n, from: i ? mins(C.times[IDS[i - 1]]) : 0 };
    return { id: "fajr", left: 1440 - n + mins(C.times.fajr), from: mins(C.times.isha) };
  }
  function times() {
    var x = next(), all = mins(C.times[x.id]) - x.from, part = Math.max(4, Math.min(100, 100 - 100 * x.left / (all > 0 ? all : all + 1440)));
    var rows = IDS.map(function (p) {
      var m = p === "sunrise" ? null : mark(TODAY, p), on = bells[p] !== false, name = t("prayer." + p);
      var c = p === x.id ? "next" : mins(C.times[p]) <= now() ? "past" : "";
      return '<li class="' + c + '">' + (m ? btn("tick:" + p, "tick", circle(m), t(m === "done" ? "tracker.unmarkLabel" : "tracker.markLabel", { prayer: name }), m === "upcoming" ? " disabled" : "") : '<span class="tick"></span>') +
        "<b>" + name + "</b><time>" + C.times[p] + "</time>" + btn("store", "bell" + (on ? " on" : ""), icon(on ? "bell" : "belloff", 17), t("alerts.toggleLabel", { prayer: name })) + "</li>";
    }).join("");
    return '<div class="row small"><span>' + C.date + "</span>" + btn("store", "chip", icon("pin", 15) + C.name) + "</div>" +
      '<h3 class="hello">' + t("home.greetingNamed", { name: C.person }) + "</h3>" +
      '<div class="card nextcard"><div class="row"><small>' + upper(t("prayer.nextPrayer")) + '</small><span class="pill">' + t("common.in", { duration: lasting(x.left) }) + "</span></div>" +
      '<p><span class="serif">' + t("prayer." + x.id) + "</span> <strong>" + C.times[x.id] + '</strong></p><i class="bar"><i style="width:' + part + '%"></i></i></div>' +
      '<div class="row hint"><span>' + t("tracker.hint") + "</span>" + btn("store", "chip streak", "🕌 " + streak()) + "</div>" +
      '<ul class="card list">' + rows + "</ul>";
  }
  function monthCells(shift) {
    var first = (date(1, shift).getDay() + 6) % 7, days = new Date(YEAR, MONTH + shift + 1, 0).getDate(), out = "";
    for (var w = 0; w < 7; w++) out += "<span class=wd>" + (D.lang === "tr" ? ["Pt", "Sa", "Ça", "Pe", "Cu", "Ct", "Pa"][w] : fmt(new Date(2026, 11, 7 + w, 12), { weekday: "narrow" })) + "</span>";
    for (var i = 0; i < first; i++) out += "<span></span>";
    for (var d = 1; d <= days; d++) {
      var known = shift === 0 && d <= TODAY;
      out += known ? btn("day:" + d, "day " + (d === TODAY ? "today" : owedOn(d) ? "owed" : "kept"), d, fmt(date(d), { day: "numeric", month: "long" })) : '<span class="day">' + d + "</span>";
    }
    return out;
  }
  function calendar(app) {
    var n = owedMonth(), m = app.month, parts = T["ramadan.until"].split("{n}");
    return '<div class="row"><h3 class="big">' + t("calendar.title") + '</h3><span class="ramadan">' + parts[0] + "<b>43</b>" + parts[1] + "</span></div>" +
      '<div class="row center">' + btn("month:-1", "round", icon(RTL ? "right" : "left", 20), t("calendar.prev"), m <= -1 ? " disabled" : "") + '<b class="month">' + fmt(date(1, m), { month: "long", year: "numeric" }).replace(/\.$/, "") + "</b>" + btn("month:1", "round", icon(RTL ? "left" : "right", 20), t("calendar.next"), m >= 1 ? " disabled" : "") + "</div>" +
      '<div class="center">' + btn("store", "kazabtn" + (n ? " owes" : ""), (n ? "<i>!</i>" : "") + t("kaza.button") + icon(RTL ? "left" : "right", 16)) + "</div>" +
      (m ? "" : '<p class="card summary">' + (n ? "<i></i>" + t("calendar.owedMonth", { count: n }) : t("calendar.noneOwedMonth")) + "</p>") +
      '<div class="card grid">' + monthCells(m) + "</div>" +
      '<p class="note">' + t("calendar.tapDay") + '</p><p class="legend"><i class="o"></i>' + t("calendar.legendOwed") + '<i class="k"></i>' + t("calendar.legendKept") + '<i class="t"></i>' + t("calendar.legendToday") + "</p>" +
      '<p class="card verse">' + t("calendar.verse") + "<small>" + t("calendar.verseRef") + "</small></p>";
  }
  function door(day) {
    var n = owedOn(day), rows = PRAYERS.map(function (p) {
      var m = mark(day, p), name = t("prayer." + p);
      return '<li class="' + m + '">' + btn("daytick:" + day + ":" + p, "tick", circle(m), t(m === "done" ? "tracker.unmarkLabel" : "tracker.markLabel", { prayer: name }), m === "upcoming" || m === "made" ? " disabled" : "") +
        "<span><b>" + name + "</b>" + (m === "owed" ? "<small>" + t("calendar.owedOne") + "</small>" : m === "made" ? "<small>" + t("calendar.madeUp") + "</small>" : "") + "</span>" +
        (m === "owed" ? btn("made:" + day + ":" + p, "act", t("calendar.makeUp")) : m === "made" ? btn("made:" + day + ":" + p, "act line", t("calendar.undo")) : "") + "</li>";
    }).join("");
    var line = day === TODAY ? t("calendar.todayHint") : n ? t("calendar.dayOwed", { count: n }) : t("calendar.dayKept");
    return '<div class="row">' + btn("shut", "round glass", icon("close", 20), t("common.close")) + '<span class="when">' + upper(fmt(date(day), { day: "numeric", month: "long" }) + " · " + hijri(date(day))) + "</span></div>" +
      '<div class="card doorcard"><h3>' + fmt(date(day), { day: "numeric", month: "long", year: "numeric", weekday: "long" }) + '</h3><p class="' + (n ? "bad" : "") + '">' + line + '</p><ul class="card list">' + rows + "</ul></div>";
  }
  function qibla() {
    var ticks = "";
    for (var i = 0; i < 72; i++) { var big = i % 18 === 0; ticks += '<path d="M140 ' + (big ? 5 : 8) + "v" + (big ? 14 : 8) + '" transform="rotate(' + i * 5 + ' 140 140)" stroke="' + (big ? "#bdb6a6" : "#ffffff2e") + '" stroke-width="' + (big ? 2 : 1) + '"/>'; }
    return '<h3 class="big">' + t("qibla.title") + '</h3><p class="sub">' + t("qibla.subtitle") + "</p>" +
      '<div class="kaaba" aria-hidden="true">🕋<i></i></div>' +
      '<div class="dial" dir="ltr" tabindex="0" role="slider" aria-label="' + esc(t("qibla.title")) + '" aria-valuemin="0" aria-valuemax="359" aria-valuenow="0"><svg viewBox="0 0 280 280"><circle cx="140" cy="140" r="139" class="face"/><g class="ring">' + ticks +
      '<text x="140" y="41" text-anchor="middle">' + t("qibla.north") + '</text></g><g class="needle"><path d="M140 205l-13-65h13z" fill="#ffffff3d"/><path d="M140 205l13-65h-13z" fill="#ffffff24"/><path d="M140 50l-13 90h13z" fill="#f6d892"/><path d="M140 50l13 90h-13z" fill="#c9973f"/></g><circle cx="140" cy="140" r="8" fill="#03110f" stroke="#e8c47f" stroke-width="2"/><circle cx="140" cy="140" r="3" fill="#e8c47f"/></svg></div>' +
      '<p class="deg" aria-live="polite"></p><p class="km"></p>' +
      (DEVICE ? btn("compass", "cta", W.compass) : '<p class="note drag">' + W.drag + "</p>");
  }
  function sun(pal) {   // the sun's path, through the day's six times
    var x0 = mins(C.times.fajr), x1 = mins(C.times.isha), rise = mins(C.times.sunrise), set = mins(C.times.maghrib);
    var X = function (m) { return 8 + 264 * (m - x0) / (x1 - x0); }, Y = function (m) { return 44 - 32 * Math.sin(Math.PI * (m - rise) / (set - rise)); };
    var path = function (a, b) { var s = "", n = 40; for (var i = 0; i <= n; i++) { var m = a + (b - a) * i / n; s += (i ? "L" : "M") + X(m).toFixed(1) + " " + Y(m).toFixed(1); } return s; };
    var n = Math.max(x0, Math.min(x1, now()));
    return '<svg class="sun" viewBox="0 0 280 66" style="' + (RTL ? "transform:scaleX(-1)" : "") + '"><path d="M4 44h272" stroke="' + pal[4] + '"/><path d="' + path(n, x1) + '" stroke="' + pal[2] + '" stroke-dasharray="3 4" stroke-width="1.5"/><path d="' + path(x0, n) + '" stroke="' + pal[3] + '" stroke-width="2"/>' +
      IDS.map(function (p) { var m = mins(C.times[p]); return '<circle cx="' + X(m) + '" cy="' + Y(m) + '" r="3" fill="' + (m <= n ? pal[3] : pal[2]) + '"/>'; }).join("") +
      '<circle cx="' + X(n) + '" cy="' + Y(n) + '" r="14" fill="' + pal[3] + '" opacity=".25"/><circle cx="' + X(n) + '" cy="' + Y(n) + '" r="7" fill="' + pal[3] + '"/></svg>';
  }
  var PAL = { night: ["#05070b", "#f4f1e8", "#8e887b", "#e8c47f", "#2c3532", "#e8c47f24"], emerald: ["#0d3a30", "#eaf7f2", "#9cc9ba", "#f3cf77", "#2f6555", "#f3cf7729"], ivory: ["#f4f1e8", "#14130f", "#5f5b50", "#8a5a00", "#cfc8b6", "#e7dfc9"] };
  function widgets() {
    var x = next(), p = PAL[widget.theme], v = D.verses[1];
    var seg = function (key, list) { return '<div class="seg">' + list.map(function (o) { return btn(key + ":" + o[0], widget[key] === o[0] ? "on" : "", o[2] ? '<i style="background:' + o[2] + '"></i>' + o[1] : o[1], "", ' aria-pressed="' + (widget[key] === o[0]) + '"'); }).join("") + "</div>"; };
    var six = '<div class="six">' + IDS.map(function (q) { return '<span class="' + (q === x.id ? "on" : "") + '">' + t("prayer." + q + ".short") + "<b>" + C.times[q] + "</b></span>"; }).join("") + "</div>";
    var head = '<div class="row"><span class="serif">' + t("prayer." + x.id) + " <b>" + C.times[x.id] + '</b></span><span class="pill">' + t("common.in", { duration: lasting(x.left) }) + "</span></div>";
    var body = widget.kind === "verse" ? '<div class="wv"><p lang="ar" dir="rtl">' + v.ar + "</p>" + (v.text ? "<p>" + esc(v.text) + "</p>" : "") + "<small>" + esc(v.ref) + "</small></div>"
      : widget.layout === "arc" ? head + sun(p) + six : widget.layout === "day" ? head + six
      : '<div class="wnext"><small>' + t("prayer.nextPrayer") + '</small><span class="serif">' + t("prayer." + x.id) + "</span><strong>" + C.times[x.id] + "</strong><small>" + t("common.in", { duration: lasting(x.left) }) + "</small></div>";
    return '<h3 class="big">' + t("widgets.title") + '</h3><div class="card wcard">' + seg("kind", [["prayer", t("widget.kind.prayer")], ["verse", t("widget.kind.verse")]]) +
      '<div class="wprev" style="--b:' + p[0] + ";--x:" + p[1] + ";--m:" + p[2] + ";--g:" + p[3] + ";--h:" + p[5] + '">' + body + "</div>" +
      (widget.kind === "prayer" ? "<h4>" + t("widgetStyle.layoutTitle") + "</h4>" + seg("layout", [["next", t("widgetStyle.layout.next")], ["day", t("widgetStyle.layout.day")], ["arc", t("widgetStyle.layout.arc")]]) : "") +
      "<h4>" + t("widgetStyle.themeTitle") + "</h4>" + seg("theme", ["night", "emerald", "ivory"].map(function (n) { return [n, t("widgetStyle.theme." + n), PAL[n][0]]; })) + btn("store", "cta", "+ " + t("widget.add")) + "</div>";
  }
  var SCENES = ["window", "courtyard", "desert", "minarets", "window"];
  function badges() {
    var a = '<a href="' + D.apple + '"><img src="' + BASE + "assets/" + D.appleBadge + '" alt="' + esc(D.appleAlt) + '"></a>', g = '<a href="' + D.play + '"><img src="' + BASE + "assets/" + D.playBadge + '" alt="' + esc(D.playAlt) + '"></a>';
    return '<div class="badges">' + (DEVICE === "ios" ? a : DEVICE === "android" ? g : a + g) + "</div>";
  }
  function feed() {
    return D.verses.map(function (v, i) {
      return '<section style="background-image:linear-gradient(#0006,#0003 30%,#0007 70%,#000b),url(' + BASE + "assets/" + SCENES[i] + '.webp)"><p class="ar" lang="ar" dir="rtl">' + v.ar + "</p>" +
        (v.text ? '<p class="tx' + (v.text.length > 75 ? " long" : "") + '">' + esc(upper(v.text)) + "</p>" : "") + '<p class="ref">– ' + esc(D.lang === "ar" ? v.ref : upper(v.ref)) + "</p>" +
        '<div class="acts">' + btn("share:" + i, "", icon("share", 26), t("ayah.share")) + btn("like:" + i, liked[i] ? "liked" : "", icon("heart", 27), t(liked[i] ? "ayah.unsave" : "ayah.save"), ' aria-pressed="' + !!liked[i] + '"') + btn("store", "", icon("ayah", 27), t("ayah.keepReading")) + "</div>" +
        btn("nextverse", "swipe", icon("up", 18) + t("ayah.swipe")) + "</section>";
    }).join("") + '<section class="more" style="background-image:linear-gradient(#0008,#000a),url(' + BASE + 'assets/sunrise.webp)"><h3>' + W.more_h + "</h3><p>" + W.more_p + "</p>" + badges() + "</section>";
  }

  // ---- one phone
  function App(box) {
    var self = this;
    this.month = 0; this.box = box; this.heading = 0; this.bearing = C.bearing; this.km = C.km; this.dial = 0; this.arrow = 0;
    var el = document.createElement("div");
    el.className = "app";
    el.innerHTML = '<div class="status" aria-hidden="true"><span></span><i></i></div><div class="screen"></div><div class="over" hidden></div><p class="toast" role="status"></p><div class="notif"><button type="button" class="open" data-act="download" tabindex="-1"><span class="mark"><svg viewBox="0 0 24 24" width="17" height="17"><path fill="currentColor" stroke="none" fill-rule="evenodd" transform="translate(3.12 1.6) scale(.06)" d="' + MARK + '"/></svg></span><span class="msg"><small>Sabah · ' + (D.lang === "ar" ? "الآن" : t("common.duration.now")) + "</small><b>" + W.note_h + "</b><span>" + W.note_p + '</span></span><img src="' + BASE + 'assets/icon-180.png" alt="" width="40" height="40"></button>' + btn("download", "wide", D.get, "", ' tabindex="-1"') + "</div><nav>" +
      ["ayah", "times", "calendar", "qibla", "settings"].map(function (n) { return btn("tab:" + n, "", icon(n, 22) + "<span>" + t("home.tab." + n) + "</span>"); }).join("") + '</nav><div class="sheet" hidden></div>';
    box.innerHTML = ""; box.appendChild(el); this.el = el;
    this.screen = el.querySelector(".screen"); this.over = el.querySelector(".over"); this.sheet = el.querySelector(".sheet"); this.toastEl = el.querySelector(".toast");
    var fit = function () { el.style.setProperty("--s", box.clientWidth / 360); };
    fit(); new ResizeObserver(fit).observe(box);
    el.addEventListener("click", function (e) {
      if (self.dragged) { self.dragged = false; return; }
      var b = e.target.closest("[data-act]");
      if (b && !b.disabled) self.act(b.dataset.act, b);
      else if (e.target === self.sheet) self.sheet.hidden = true;
    });
    this.go(box.dataset.app);
    this.notify();
  }
  // Twelve seconds after the phone comes into view a notification drops in, like Android's, and stays
  // until it's swiped away (or Escape is pressed); then it's gone for this visit.
  App.prototype.notify = function () {
    var self = this, n = this.el.querySelector(".notif"), seen = !window.IntersectionObserver, passed = 0, from = null, dx = 0, dy = 0;
    if (!seen) new IntersectionObserver(function (e) { seen = e[e.length - 1].isIntersecting; }, { threshold: 0.3 }).observe(this.box);
    var set = function (on) { n.classList.toggle("on", on); n.querySelectorAll("button").forEach(function (b) { b.tabIndex = on ? 0 : -1; }); };
    var timer = setInterval(function () {
      if (!seen || document.hidden || !self.sheet.hidden || !self.over.hidden || ++passed < 12) return;
      clearInterval(timer); set(true);
    }, 1000);
    this.quiet = function () { clearInterval(timer); set(false); };
    n.addEventListener("pointerdown", function (e) { from = [e.clientX, e.clientY]; dx = dy = 0; });
    window.addEventListener("pointermove", function (e) {
      if (!from) return;
      var k = self.box.clientWidth / 360;
      dx = (e.clientX - from[0]) / k; dy = Math.min(0, (e.clientY - from[1]) / k);
      if (Math.abs(dx) > Math.abs(dy)) dy = 0; else dx = 0;
      n.style.transition = "none"; n.style.transform = "translate(" + dx + "px," + dy + "px)"; n.style.opacity = 1 - Math.abs(dx) / 400;
    });
    var up = function () {
      if (!from) return;
      from = null; n.style.transition = "";
      if (Math.abs(dx) > 5 || dy < -5) { self.dragged = true; setTimeout(function () { self.dragged = false; }, 50); }
      if (Math.abs(dx) > 90 || dy < -25) {
        n.style.transform = dx ? "translateX(" + Math.sign(dx) * 400 + "px)" : ""; self.quiet();
      } else { n.style.transform = n.style.opacity = ""; }
    };
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && n.classList.contains("on")) self.quiet(); });
    window.addEventListener("pointerup", up); window.addEventListener("pointercancel", up);
  };
  App.prototype.go = function (tab) {
    this.tab = tab; this.over.hidden = true;
    this.el.dataset.tab = tab;
    this.el.querySelectorAll("nav button").forEach(function (b) { b.setAttribute("aria-pressed", b.dataset.act === "tab:" + tab); });
    this.draw(); this.screen.scrollTop = 0;
  };
  App.prototype.draw = function () {
    this.el.querySelector(".status span").textContent = clock(now());
    var focus = document.activeElement && this.el.contains(document.activeElement) ? document.activeElement.dataset.act : "", top = this.screen.scrollTop;
    if (this.tab === "ayah") {
      if (!this.screen.querySelector(".feed")) {
        this.screen.innerHTML = '<div class="feedtop">' + btn("store", "round glass", icon("grid", 20), t("feed.collections")) + btn("tab:calendar", "round glass daybtn", "<b>" + TODAY + "</b><small>" + upper(fmt(date(TODAY), { weekday: "short" })).replace(".", "") + "</small>", t("calendar.open")) + btn("store", "round glass", icon("hands", 21), t("feed.dua")) + '</div><div class="feed" tabindex="0">' + feed() + "</div>";
        this.dragFeed(this.screen.querySelector(".feed"));
      }
    } else if (this.tab === "qibla") {
      if (!this.screen.querySelector(".dial")) { this.screen.innerHTML = qibla(); this.dragDial(this.screen.querySelector(".dial")); this.turn(this.heading); }
    } else {
      this.screen.innerHTML = this.tab === "times" ? times() : this.tab === "calendar" ? calendar(this) : widgets();
      this.screen.scrollTop = top;
    }
    if (this.day && !this.over.hidden) this.over.innerHTML = door(this.day);
    if (focus) { var f = this.el.querySelector('[data-act="' + focus + '"]:not(:disabled)'); if (f) f.focus({ preventScroll: true }); }
  };
  App.prototype.toast = function (s) {
    var p = this.toastEl; p.textContent = s; p.classList.add("on");
    clearTimeout(this.tt); this.tt = setTimeout(function () { p.classList.remove("on"); }, 2200);
  };
  App.prototype.store = function () {
    if (DEVICE) { location.href = STORE[DEVICE]; return; }
    this.sheet.innerHTML = "<div>" + btn("nosheet", "round", icon("close", 18), t("common.close")) + "<h3>" + W.sheet_h + "</h3><p>" + W.sheet_p + '</p><img class="qrc" src="' + BASE + 'assets/qr.svg" alt="' + esc(D.qrAlt) + '">' + badges() + "</div>";
    this.sheet.hidden = false; this.sheet.querySelector("button").focus({ preventScroll: true });
  };
  // A verse with its reference and Sabah's link: the phone's own share menu, or a few choices where there is none.
  App.prototype.share = function (v) {
    var self = this, text = (v.text ? v.ar + "\n\n“" + v.text + "”" : v.ar) + "\n– " + v.ref, all = text + "\n\nSabah: " + D.link, e = encodeURIComponent;
    this.sharing = all;
    var choose = function () {
      var to = function (name, url) { return '<a target="_blank" rel="noopener" href="' + esc(url) + '">' + name + "</a>"; };
      self.sheet.innerHTML = "<div>" + btn("nosheet", "round", icon("close", 18), t("common.close")) + "<h3>" + t("ayah.share") + '</h3><p class="quote">' + esc(v.text || v.ar) + "<br>– " + esc(v.ref) + '</p><div class="to">' +
        to("WhatsApp", "https://wa.me/?text=" + e(all)) + to("Telegram", "https://t.me/share/url?url=" + e(D.link) + "&text=" + e(text)) + to(W.mail, "mailto:?subject=Sabah&body=" + e(all)) + btn("copy", "", W.copy) + "</div></div>";
      self.sheet.hidden = false; self.sheet.querySelector("button").focus({ preventScroll: true });
    };
    if (!DEVICE || !navigator.share) return choose();
    navigator.share({ text: all }).catch(function (err) { if (err.name !== "AbortError") choose(); });   // closing the menu is no error
  };
  App.prototype.act = function (a, b) {
    var x = a.split(":"), k = x[0], self = this;
    if (k === "tab") return this.go(x[1]);
    if (k === "store" || k === "download") return this.store();
    if (k === "nosheet") { this.sheet.hidden = true; return; }
    if (k === "nextverse") { var f = this.screen.querySelector(".feed"); f.scrollBy({ top: f.clientHeight, behavior: "smooth" }); return; }
    if (k === "like") {
      liked[x[1]] = !liked[x[1]];
      document.querySelectorAll('[data-act="' + a + '"]').forEach(function (h) { h.classList.toggle("liked", liked[x[1]]); h.setAttribute("aria-pressed", liked[x[1]]); h.setAttribute("aria-label", t(liked[x[1]] ? "ayah.unsave" : "ayah.save")); });
      return;
    }
    if (k === "share") return this.share(D.verses[x[1]]);
    if (k === "copy") {
      navigator.clipboard.writeText(this.sharing).then(function () { b.textContent = W.copied; }, function () { window.prompt("", self.sharing); });
      return;
    }
    if (k === "compass") return this.compass(b);
    if (k === "month") this.month = Math.max(-1, Math.min(1, this.month + +x[1]));
    if (k === "tick" && toggle(TODAY, x[1])) this.toast(t("tracker.accepted"));
    if (k === "daytick" && toggle(+x[1], x[2])) this.toast(t("tracker.accepted"));
    if (k === "made") { var l = made[x[1]] = made[x[1]] || [], i = l.indexOf(x[2]); if (i < 0) l.push(x[2]); else l.splice(i, 1); }
    if (k === "kind" || k === "layout" || k === "theme") widget[k] = x[1];
    if (k === "day") {
      this.day = +x[1];
      var r = b.getBoundingClientRect(), q = this.box.getBoundingClientRect();
      this.over.style.transformOrigin = (r.x + r.width / 2 - q.x) / q.width * 100 + "% " + (r.y + r.height / 2 - q.y) / q.height * 100 + "%";
      this.over.style.backgroundImage = "linear-gradient(#0006,#0002 25%,#0007 55%,#000d),url(" + BASE + "assets/" + SCENES[this.day % 4] + ".webp)";
      this.over.hidden = false;
      setTimeout(function () { var c = self.over.querySelector("button"); if (c) c.focus({ preventScroll: true }); }, 0);
    }
    if (k === "shut") { this.over.hidden = true; }
    apps.forEach(function (p) { p.draw(); });
  };
  // The mouse can pull the verses up like a finger does; touch and the wheel scroll by themselves.
  App.prototype.dragFeed = function (f) {
    var self = this, y = null, top;
    f.addEventListener("pointerdown", function (e) { if (e.pointerType === "mouse") { y = e.clientY; top = f.scrollTop; } });
    window.addEventListener("pointermove", function (e) { if (y !== null && Math.abs(e.clientY - y) > 5) { f.style.scrollSnapType = "none"; f.scrollTop = top - (e.clientY - y) / (self.box.clientWidth / 360); } });
    window.addEventListener("pointerup", function (e) {
      if (y === null) return;
      var d = y - e.clientY, h = f.clientHeight; y = null;
      if (Math.abs(d) <= 5) return;
      self.dragged = f.contains(e.target); setTimeout(function () { self.dragged = false; }, 50);
      f.scrollTo({ top: Math.round(top / h) * h + (Math.abs(d) > 40 ? Math.sign(d) * h : 0), behavior: "smooth" });
      setTimeout(function () { f.style.scrollSnapType = ""; }, 500);
    });
  };

  // ---- Qibla
  function short(a) { return ((a % 360) + 540) % 360 - 180; }
  App.prototype.turn = function (h) {
    this.heading = (h % 360 + 360) % 360;
    this.dial += short(this.heading - this.dial); this.arrow += short(this.bearing - this.heading - this.arrow);   // the short way round
    var s = this.screen, ok = Math.abs(short(this.bearing - this.heading)) < 4;
    if (!s.querySelector(".dial")) return;
    s.querySelector(".ring").style.transform = "rotate(" + -this.dial + "deg)";
    s.querySelector(".needle").style.transform = "rotate(" + this.arrow + "deg)";
    s.querySelector(".dial").setAttribute("aria-valuenow", Math.round(this.heading));
    s.classList.toggle("aligned", ok);
    if (ok && !this.ok && this.live && navigator.vibrate) navigator.vibrate(30);
    this.ok = ok;
    s.querySelector(".deg").textContent = ok ? t("qibla.aligned") : t("qibla.degrees", { deg: Math.round(this.bearing) });
    s.querySelector(".km").textContent = (this.live || this.here ? "" : C.name + " · ") + t("qibla.distance", { km: Math.round(this.km) });
  };
  App.prototype.dragDial = function (el) {
    var self = this, last = null;
    var angle = function (e) { var r = el.getBoundingClientRect(); return Math.atan2(e.clientY - r.y - r.height / 2, e.clientX - r.x - r.width / 2) * 180 / Math.PI; };
    el.addEventListener("pointerdown", function (e) { if (self.live) return; last = angle(e); el.setPointerCapture(e.pointerId); });
    el.addEventListener("pointermove", function (e) { if (last === null) return; var a = angle(e); self.turn(self.heading - short(a - last)); last = a; });
    ["pointerup", "pointercancel"].forEach(function (n) { el.addEventListener(n, function () { last = null; }); });
    el.addEventListener("keydown", function (e) { var d = { ArrowRight: 3, ArrowUp: 3, ArrowLeft: -3, ArrowDown: -3 }[e.key]; if (d && !self.live) { e.preventDefault(); self.turn(self.heading + d); } });
  };
  function toKaaba(lat, lon) {
    var r = Math.PI / 180, a = lat * r, b = 21.4225 * r, l = (39.8262 - lon) * r;
    var h = Math.pow(Math.sin((b - a) / 2), 2) + Math.cos(a) * Math.cos(b) * Math.pow(Math.sin(l / 2), 2);
    return { deg: (Math.atan2(Math.sin(l), Math.cos(a) * Math.tan(b) - Math.sin(a) * Math.cos(l)) / r + 360) % 360, km: 2 * 6371 * Math.asin(Math.sqrt(h)) };
  }
  // On a phone: the real Qibla, from where the visitor is and the phone's own compass. The place stays on the phone.
  App.prototype.compass = function (b) {
    var self = this, say = function (s, link) { b.outerHTML = '<p class="note live">' + s + "</p>" + (link ? btn("store", "cta", D.get) : ""); };
    if (b.dataset.busy) return;
    b.dataset.busy = 1;
    var O = window.DeviceOrientationEvent;
    // iPhone asks for the compass, and only right after a tap: before anything else.
    var allowed = O && O.requestPermission ? O.requestPermission().catch(function () { return "denied"; }) : Promise.resolve(O ? "granted" : "denied");
    b.textContent = W.finding;
    var place = new Promise(function (ok, no) { if (navigator.geolocation) navigator.geolocation.getCurrentPosition(ok, no, { timeout: 20000, maximumAge: 600000 }); else no(); });
    var model = new Promise(function (ok, no) { if (window.declination) return ok(); var s = document.createElement("script"); s.src = BASE + "assets/wmm.js"; s.onload = ok; s.onerror = no; document.head.appendChild(s); });
    allowed.then(function (p) {
      return Promise.all([place, model]).then(function (r) {
        var c = r[0].coords, q = toKaaba(c.latitude, c.longitude), decl = window.declination(c.latitude, c.longitude, new Date().getFullYear() + new Date().getMonth() / 12);
        self.bearing = q.deg; self.km = q.km; self.here = true; self.turn(self.heading);
        if (p !== "granted") return say(t("qibla.noCompass"), true);
        var got = false, name = "ondeviceorientationabsolute" in window ? "deviceorientationabsolute" : "deviceorientation";
        var on = function (e) {
          // iPhone gives the heading itself; Android the turn from north, counted the other way. Both from magnetic north.
          var h = typeof e.webkitCompassHeading === "number" ? (e.webkitCompassAccuracy < 0 ? null : e.webkitCompassHeading) : e.absolute && e.alpha !== null ? 360 - e.alpha : null;
          if (h === null) return;
          h += decl + ((screen.orientation && screen.orientation.angle) || 0);
          if (!got) { got = true; self.live = true; self.heading = (h + 360) % 360; if (b.isConnected) say(W.live); }
          self.turn(self.heading + short(h - self.heading) * 0.25);   // steadies the needle
        };
        window.addEventListener(name, on);
        setTimeout(function () { if (!got) { window.removeEventListener(name, on); if (b.isConnected) say(t("qibla.noCompass"), true); } }, 4000);
      });
    }).catch(function () { delete b.dataset.busy; b.textContent = W.compass; self.toast(W.nolocation); });
  };

  // The pictures further down open that screen in the working phone.
  document.querySelectorAll("a[data-open]").forEach(function (a) { a.addEventListener("click", function () { apps[0].go(a.dataset.open); }); });

  var apps = [].map.call(document.querySelectorAll("[data-app]"), function (b) { return new App(b); });
  setInterval(function () { apps.forEach(function (a) { if (a.tab === "times" || a.tab === "settings") a.draw(); else a.el.querySelector(".status span").textContent = clock(now()); }); }, 20000);
  window.sabahApps = apps;
})();
