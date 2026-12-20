/* Looks Right — Minimal progressive enhancement for example tiles, install tabs, and copy buttons. */
(function () {
  "use strict";

  function initExampleDrawer() {
    var drawer = document.getElementById("example-drawer");
    if (!drawer) return;

    var tilesGrid = document.querySelector(".tiles-grid");
    var triggers = Array.prototype.slice.call(document.querySelectorAll("[data-drawer-target]"));
    var panels = Array.prototype.slice.call(drawer.querySelectorAll(".drawer-panel"));
    var closeButtons = Array.prototype.slice.call(drawer.querySelectorAll("[data-drawer-close]"));

    function closeAll() {
      drawer.hidden = true;
      drawer.removeAttribute("data-active-row");
      if (tilesGrid) tilesGrid.classList.remove("has-active");
      triggers.forEach(function (btn) {
        btn.setAttribute("aria-expanded", "false");
      });
      panels.forEach(function (panel) {
        panel.hidden = true;
      });
    }

    function openTarget(trigger) {
      var targetId = trigger.getAttribute("data-drawer-target");
      var wasOpen = trigger.getAttribute("aria-expanded") === "true";
      if (wasOpen) {
        closeAll();
        return;
      }

      var row = trigger.getAttribute("data-row") || "2";
      drawer.setAttribute("data-active-row", row);
      if (tilesGrid) tilesGrid.classList.add("has-active");
      triggers.forEach(function (btn) {
        btn.setAttribute("aria-expanded", btn === trigger ? "true" : "false");
      });
      panels.forEach(function (panel) {
        panel.hidden = panel.id !== targetId;
      });
      drawer.hidden = false;

      if (window.innerWidth <= 760) {
        var rect = drawer.getBoundingClientRect();
        if (rect.bottom > window.innerHeight) {
          drawer.scrollIntoView({ behavior: "smooth", block: "nearest" });
        }
      }
    }

    triggers.forEach(function (btn) {
      btn.addEventListener("click", function () {
        openTarget(btn);
      });
    });

    closeButtons.forEach(function (btn) {
      btn.addEventListener("click", closeAll);
    });
  }

  function initTabs(group) {
    var tabs = Array.prototype.slice.call(group.querySelectorAll('[role="tab"]'));
    if (!tabs.length) return;
    var isInstallTabs = group.getAttribute("data-tabs") === "install";
    var pulseTimer = null;

    function syncStarter(targetTab) {
      if (!isInstallTabs) return;
      var note = document.getElementById("starter-note");
      var platformEl = document.getElementById("starter-platform");
      if (!note || !platformEl) return;

      var key = targetTab.id.replace(/^tab-/, "");
      platformEl.textContent = targetTab.textContent.trim();
      Array.prototype.slice.call(note.querySelectorAll("[data-starter-hint]")).forEach(function (hint) {
        hint.hidden = hint.getAttribute("data-starter-hint") !== key;
      });

      note.classList.remove("is-pulse");
      void note.offsetWidth;
      note.classList.add("is-pulse");
      if (pulseTimer) window.clearTimeout(pulseTimer);
      pulseTimer = window.setTimeout(function () {
        note.classList.remove("is-pulse");
      }, 320);
    }

    function activate(targetTab, focusTab) {
      tabs.forEach(function (tab) {
        var selected = tab === targetTab;
        tab.setAttribute("aria-selected", selected ? "true" : "false");
        tab.setAttribute("tabindex", selected ? "0" : "-1");
        var panelId = tab.getAttribute("aria-controls");
        var panel = panelId ? document.getElementById(panelId) : null;
        if (panel) {
          panel.hidden = !selected;
        }
      });
      syncStarter(targetTab);
      if (focusTab) {
        targetTab.focus();
      }
    }

    tabs.forEach(function (tab, index) {
      tab.addEventListener("click", function () {
        activate(tab, false);
      });

      tab.addEventListener("keydown", function (event) {
        var nextIndex = null;
        if (event.key === "ArrowRight") {
          nextIndex = (index + 1) % tabs.length;
        } else if (event.key === "ArrowLeft") {
          nextIndex = (index - 1 + tabs.length) % tabs.length;
        } else if (event.key === "Home") {
          nextIndex = 0;
        } else if (event.key === "End") {
          nextIndex = tabs.length - 1;
        }
        if (nextIndex !== null) {
          event.preventDefault();
          activate(tabs[nextIndex], true);
        }
      });
    });
  }

  function copyText(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(text);
    }
    return new Promise(function (resolve, reject) {
      try {
        var ta = document.createElement("textarea");
        ta.value = text;
        ta.setAttribute("readonly", "");
        ta.style.position = "fixed";
        ta.style.left = "-9999px";
        document.body.appendChild(ta);
        ta.select();
        var ok = document.execCommand("copy");
        document.body.removeChild(ta);
        if (ok) resolve();
        else reject(new Error("Copy failed"));
      } catch (err) {
        reject(err);
      }
    });
  }

  function initCopyButtons() {
    var copiedLabel = document.body.getAttribute("data-copied") || "Copied";
    var fallbackLabel = document.body.getAttribute("data-copy-fallback") || "Select & copy";
    var buttons = Array.prototype.slice.call(document.querySelectorAll("[data-copy-target]"));
    buttons.forEach(function (btn) {
      var originalLabel = btn.textContent;
      var timer = null;

      btn.addEventListener("click", function () {
        var selector = btn.getAttribute("data-copy-target");
        var source = selector ? document.getElementById(selector) : null;
        if (!source) return;
        var text = source.textContent.trim();

        copyText(text)
          .then(function () {
            btn.textContent = copiedLabel;
            if (timer) window.clearTimeout(timer);
            timer = window.setTimeout(function () {
              btn.textContent = originalLabel;
            }, 1600);
          })
          .catch(function () {
            btn.textContent = fallbackLabel;
            if (timer) window.clearTimeout(timer);
            timer = window.setTimeout(function () {
              btn.textContent = originalLabel;
            }, 1600);
          });
      });
    });
  }

  function initLangSwitcher() {
    var menu = document.getElementById("lang-menu");
    if (!menu) return;
    var toggle = menu.querySelector(".lang-toggle");

    document.addEventListener("click", function (event) {
      if (menu.open && !menu.contains(event.target)) {
        menu.open = false;
      }
    });

    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && menu.open) {
        menu.open = false;
        if (toggle) toggle.focus();
      }
    });
  }

  initExampleDrawer();
  document.querySelectorAll("[data-tabs]").forEach(initTabs);
  initCopyButtons();
  initLangSwitcher();
})();
