// On a phone the download button at the top goes straight to that phone's store.
(function () {
  var get = document.querySelector("nav .get"), c = document.documentElement.classList;
  var store = c.contains("android") ? get.dataset.android : c.contains("ios") ? get.dataset.ios : "";
  if (store) get.href = store;
})();

// The language menu closes when something else is tapped, or with Escape.
(function () {
  var langs = document.querySelector(".langs");
  document.addEventListener("click", function (e) { if (!langs.contains(e.target)) langs.open = false; });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && langs.open) { langs.open = false; langs.querySelector("summary").focus(); }
  });
})();
