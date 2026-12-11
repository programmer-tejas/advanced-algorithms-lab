// Copy-code button (practical pages) and search filter (home page).
(function () {
  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text);
    }
    return new Promise(function (resolve, reject) {
      var ta = document.createElement("textarea");
      ta.value = text;
      ta.setAttribute("readonly", "");
      ta.style.position = "fixed";
      ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.select();
      try { document.execCommand("copy") ? resolve() : reject(); } catch (e) { reject(e); }
      document.body.removeChild(ta);
    });
  }

  document.querySelectorAll(".copy-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var code = document.getElementById(btn.dataset.target);
      copyText(code.textContent).then(function () {
        btn.textContent = "Copied ✓";
        btn.classList.add("copied");
      }, function () {
        btn.textContent = "Press Ctrl+C";
        var r = document.createRange();
        r.selectNodeContents(code);
        var s = window.getSelection();
        s.removeAllRanges();
        s.addRange(r);
      });
      setTimeout(function () {
        btn.textContent = "Copy Code";
        btn.classList.remove("copied");
      }, 2000);
    });
  });

  // IDT self-test: hide answers, tap a question to reveal its answer
  document.querySelectorAll(".toggle-ans").forEach(function (btn) {
    var list = btn.closest("section").querySelector(".qa-list");
    btn.addEventListener("click", function () {
      var hide = list.classList.toggle("hide");
      list.querySelectorAll(".qa.show").forEach(function (li) { li.classList.remove("show"); });
      btn.textContent = hide ? "Show all answers" : "Hide answers (self-test)";
      btn.setAttribute("aria-pressed", hide ? "true" : "false");
    });
    list.addEventListener("click", function (e) {
      var li = e.target.closest(".qa");
      if (li && list.classList.contains("hide")) li.classList.toggle("show");
    });
  });

  var q = document.getElementById("q");
  if (!q) return;
  var cards = Array.prototype.slice.call(document.querySelectorAll(".pcard"));
  var count = document.getElementById("count");
  var empty = document.getElementById("empty");
  function filter() {
    var terms = q.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
    var shown = 0;
    cards.forEach(function (c) {
      var hay = c.dataset.search;
      var ok = terms.every(function (t) { return hay.indexOf(t) !== -1; });
      c.hidden = !ok;
      if (ok) shown++;
    });
    count.textContent = shown + (shown === 1 ? " practical" : " practicals");
    empty.hidden = shown !== 0;
  }
  q.addEventListener("input", filter);
  document.addEventListener("keydown", function (e) {
    if (e.key === "/" && document.activeElement !== q) { e.preventDefault(); q.focus(); }
  });
})();
