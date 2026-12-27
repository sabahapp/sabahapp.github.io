// Marks the page with the visitor's phone type, so it can lead with the right store.
(function () {
  var ua = navigator.userAgent;
  var d = /android/i.test(ua) ? "android"
    : /iPhone|iPad|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1) ? "ios" : "";
  if (d) document.documentElement.classList.add(d);
})();
