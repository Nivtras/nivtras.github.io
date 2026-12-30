// Dil: adresteki #tr (oyunlar böyle açar), sonra sitede seçilen dil, sonra tarayıcının dili, sonra İngilizce.
(function () {
  var ANA = { en: "Home", tr: "Ana sayfa", de: "Startseite", fr: "Accueil", it: "Home", es: "Inicio", pt: "Início", pl: "Strona główna", id: "Beranda" };
  var sec = document.getElementById("dil");
  function tani(k) { k = (k || "").toLowerCase().split("-")[0]; if (k === "in") k = "id"; return ANA[k] ? k : ""; }
  function sakla(k) { try { if (k) localStorage.setItem("dil", k); return localStorage.getItem("dil"); } catch (e) { return ""; } }
  function ac(d) {
    document.querySelectorAll("main > section").forEach(function (s) { s.classList.toggle("acik", s.id === d); });
    var b = document.getElementById(d);
    document.documentElement.lang = b.lang;
    document.title = b.querySelector("h1").textContent;
    sec.value = d;
    document.querySelectorAll("[data-ana]").forEach(function (a) { a.href = "./?dil=" + d; a.querySelector("span").textContent = ANA[d]; });
  }
  function bul() { ac(tani(location.hash.slice(1)) || tani(sakla()) || tani(navigator.language) || "en"); }
  sec.addEventListener("change", function () { sakla(this.value); history.replaceState(null, "", "#" + this.value); ac(this.value); });
  addEventListener("hashchange", function () { bul(); scrollTo(0, 0); });
  bul();
})();
