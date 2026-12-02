/* =========================================================
   抽選ノート — サイト共通スクリプト
   ・残り時間バッジの再計算（表示のたびに現在時刻で更新）
   ・カテゴリ／キーワード／店舗での絞り込み
   ・並び替え（締切順・価格順・店舗順）
   ・比較表の同期、モバイルメニュー
   ========================================================= */
(function () {
  "use strict";

  var $ = function (sel, root) { return (root || document).querySelector(sel); };
  var $$ = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };

  /* ---------- 残り時間 ---------- */
  function pad(n) { return (n < 10 ? "0" : "") + n; }

  function remainingText(endIso) {
    var end = new Date(endIso).getTime();
    var now = Date.now();
    var diff = end - now;
    if (isNaN(end)) return { text: "—", level: "normal" };
    if (diff <= 0) return { text: "受付終了", level: "ended" };

    var hours = diff / 36e5;
    if (hours < 1) return { text: "あと" + Math.max(1, Math.floor(diff / 6e4)) + "分", level: "urgent" };
    if (hours < 24) return { text: "あと" + Math.floor(hours) + "時間", level: "urgent" };

    var days = Math.max(1, Math.round(hours / 24));
    if (days <= 3) return { text: "あと" + days + "日", level: "urgent" };
    if (days <= 14) return { text: "あと" + days + "日", level: "soon" };
    return { text: "あと" + days + "日", level: "normal" };
  }

  function applyBadges() {
    $$("[data-end]").forEach(function (el) {
      var badge = $("[data-badge]", el) || (el.matches("[data-badge]") ? el : null);
      if (!badge) return;
      var r = remainingText(el.getAttribute("data-end"));
      badge.textContent = r.text;
      badge.className = "badge badge--" + r.level;
    });
  }

  function applyHeroCountdown() {
    var box = $("[data-hero-count]");
    if (!box) return;
    var iso = box.getAttribute("data-end");
    var r = remainingText(iso);
    var num = $(".js-count-num", box);
    var unit = $(".js-count-unit", box);
    if (!num || !unit) return;
    var m = r.text.match(/^あと([0-9]+)(分|時間|日)$/);
    if (!m) {
      num.textContent = "—";
      unit.textContent = r.text;
      return;
    }
    num.textContent = m[1];
    unit.textContent = m[2] + "後";
  }

  /* ---------- 絞り込み・並び替え ---------- */
  var listEl = $("#lotteryList");
  var cards = listEl ? $$(".tcard", listEl) : [];
  var rows = $$("#compareBody tr");
  var emptyEl = $("#emptyState");
  var countEl = $("#resultCount");
  var chipBox = $("#catChips");

  var state = { cat: "all", q: "", sort: "soon" };

  function normalize(s) {
    return (s || "").toLowerCase().replace(/\s+/g, " ").trim();
  }

  function matches(el) {
    if (state.cat !== "all" && el.getAttribute("data-cat") !== state.cat) return false;
    if (!state.q) return true;
    var hay = el.getAttribute("data-search") || "";
    return state.q.split(" ").every(function (w) { return hay.indexOf(w) !== -1; });
  }

  function sortKey(el) {
    if (state.sort === "price") {
      var p = el.getAttribute("data-price");
      return p === null || p === "" ? Number.MAX_SAFE_INTEGER : Number(p);
    }
    if (state.sort === "shop") return el.getAttribute("data-shop") || "";
    return el.getAttribute("data-end") || "9999";
  }

  function render() {
    var visible = 0;
    cards.forEach(function (card) {
      var ok = matches(card);
      card.hidden = !ok;
      if (ok) visible += 1;
    });
    rows.forEach(function (row) {
      row.hidden = !matches(row);
    });

    if (countEl) {
      countEl.innerHTML = "<b>" + visible + "</b> 件を表示 <span>／ 全" + cards.length + "件</span>";
    }
    if (emptyEl) emptyEl.hidden = visible !== 0;

    // 並び替え（カードと表の両方）
    if (listEl) {
      cards.slice().sort(function (a, b) {
        var ka = sortKey(a), kb = sortKey(b);
        if (ka === kb) return 0;
        return ka > kb ? 1 : -1;
      }).forEach(function (card) { listEl.appendChild(card); });
    }
    var tbody = $("#compareBody");
    if (tbody) {
      rows.slice().sort(function (a, b) {
        var ka = sortKey(a), kb = sortKey(b);
        if (ka === kb) return 0;
        return ka > kb ? 1 : -1;
      }).forEach(function (row) { tbody.appendChild(row); });
    }
  }

  function setCat(cat) {
    state.cat = cat;
    if (chipBox) {
      $$(".chip", chipBox).forEach(function (c) {
        c.setAttribute("aria-pressed", String(c.getAttribute("data-cat") === cat));
      });
    }
    render();
  }

  if (chipBox) {
    chipBox.addEventListener("click", function (e) {
      var btn = e.target.closest(".chip");
      if (!btn) return;
      setCat(btn.getAttribute("data-cat"));
    });
  }

  var searchInput = $("#searchInput");
  var clearBtn = $("#clearBtn");
  if (searchInput) {
    searchInput.addEventListener("input", function () {
      state.q = normalize(searchInput.value);
      if (clearBtn) clearBtn.classList.toggle("show", searchInput.value.length > 0);
      render();
    });
  }
  if (clearBtn) {
    clearBtn.addEventListener("click", function () {
      searchInput.value = "";
      state.q = "";
      clearBtn.classList.remove("show");
      searchInput.focus();
      render();
    });
  }

  var sortSelect = $("#sortSelect");
  if (sortSelect) {
    sortSelect.addEventListener("change", function () {
      state.sort = sortSelect.value;
      render();
    });
  }

  var resetBtn = $("#resetBtn");
  if (resetBtn) {
    resetBtn.addEventListener("click", function () {
      state.cat = "all";
      state.q = "";
      state.sort = "soon";
      if (searchInput) searchInput.value = "";
      if (clearBtn) clearBtn.classList.remove("show");
      if (sortSelect) sortSelect.value = "soon";
      setCat("all");
      render();
    });
  }

  // サイドバー「店舗から探す」→ キーワード検索に反映
  var shopList = $("#shopList");
  if (shopList) {
    shopList.addEventListener("click", function (e) {
      var btn = e.target.closest("button[data-shop]");
      if (!btn) return;
      if (!searchInput) return;
      searchInput.value = btn.getAttribute("data-shop");
      state.q = normalize(searchInput.value);
      if (clearBtn) clearBtn.classList.add("show");
      setCat("all");
      var target = document.getElementById("lotteryList");
      if (target) target.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  }

  /* ---------- モバイルメニュー ---------- */
  var navToggle = $("#navToggle");
  var globalNav = $("#globalNav");
  if (navToggle && globalNav) {
    navToggle.addEventListener("click", function () {
      var open = globalNav.classList.toggle("open");
      navToggle.setAttribute("aria-expanded", String(open));
    });
    $$("a", globalNav).forEach(function (a) {
      a.addEventListener("click", function () {
        globalNav.classList.remove("open");
        navToggle.setAttribute("aria-expanded", "false");
      });
    });
  }

  /* ---------- 検索プレースホルダー（幅に合わせる） ---------- */
  function syncPlaceholder() {
    if (!searchInput) return;
    searchInput.placeholder = window.innerWidth < 560
      ? "商品名・店舗で検索"
      : "商品名・店舗で検索（例：ポケカ、atmos、ガンプラ）";
  }
  syncPlaceholder();
  window.addEventListener("resize", syncPlaceholder);

  /* ---------- 初期化 ---------- */
  applyBadges();
  applyHeroCountdown();
  render();

  // 締切の残り時間は1分ごとに更新
  var heroEnd = $("[data-hero-count]");
  var anyEnd = cards.length || heroEnd;
  if (anyEnd) {
    setInterval(function () {
      applyBadges();
      applyHeroCountdown();
    }, 60000);
  }

  // 記事ページ：目次の現在位置表示
  var tocLinks = $$(".toc-side a[href^='#'], .toc a[href^='#']");
  if (tocLinks.length && "IntersectionObserver" in window) {
    var map = {};
    tocLinks.forEach(function (a) {
      map[a.getAttribute("href").slice(1)] = a;
    });
    var obs = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        var a = map[en.target.id];
        if (!a) return;
        if (en.isIntersecting) {
          tocLinks.forEach(function (x) { x.style.color = ""; x.style.fontWeight = ""; });
          a.style.color = "#2c4a7c";
          a.style.fontWeight = "800";
        }
      });
    }, { rootMargin: "-30% 0px -60% 0px" });
    Object.keys(map).forEach(function (id) {
      var t = document.getElementById(id);
      if (t) obs.observe(t);
    });
  }
})();
