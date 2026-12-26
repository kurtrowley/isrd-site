// The Sign in button in the menu. It asks the studio server who is signed in (GET /api/who, by the cookie every ISRD address shares) and, for
// someone who is, puts their name there with a small menu. If the server cannot be reached the page keeps its plain Sign in link.
// The studios' own front pages (studios.isrd.com, sims.isrd.com, sandbox.isrd.com) load this file too.
(function () {
  "use strict";
  var SERVER = "https://writer.isrd.com", STUDIOS = "https://studios.isrd.com/", KEY = "isrd-signed-in";
  var link, menu;
  var kept = {
    get: function () { try { return sessionStorage.getItem(KEY) || ""; } catch (e) { return ""; } },
    set: function (name) { try { if (name) sessionStorage.setItem(KEY, name); else sessionStorage.removeItem(KEY); } catch (e) { /* private window */ } }
  };
  var here = function () { return encodeURIComponent(location.href); };

  function item(text, href) {
    var a = document.createElement("a");
    a.textContent = text;
    a.href = href;
    return a;
  }

  function show(name) {
    if (menu) { menu.remove(); menu = null; }
    link.hidden = !!name;
    if (!name) return;
    menu = document.createElement("details");
    menu.className = "account";
    var top = document.createElement("summary"), list = document.createElement("div"), who = document.createElement("span");
    who.textContent = name;
    top.title = "Signed in as " + name;
    top.append(who);
    var out = item("Sign out", SERVER + "/signin/?out=1&next=" + here());
    out.addEventListener("click", function () { kept.set(""); });
    list.append(item("ISRD Studios", STUDIOS), item("Your account", SERVER + "/#/settings/account"), out);
    menu.append(top, list);
    link.after(menu);
  }

  function check() {
    fetch(SERVER + "/api/who", { credentials: "include", cache: "no-store" })
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(function (me) {
        var name = me.signed_in ? me.name : "";
        if (name !== (menu ? kept.get() : "")) show(name);
        kept.set(name);
      })
      .catch(function () { /* the server is resting: leave the page as it is */ });
  }

  document.addEventListener("DOMContentLoaded", function () {
    link = document.querySelector("header .signin[data-account]");
    if (!link) return;
    // Sign in comes back to this page; from isrd.com's home page it goes on to the studios (the address in the link itself).
    if (!(location.hostname === "isrd.com" && location.pathname === "/")) link.href = SERVER + "/signin/?next=" + here();
    if (kept.get()) show(kept.get());                      // no flicker from page to page
    check();
  });
  window.addEventListener("pageshow", function (ev) { if (ev.persisted && link) { show(kept.get()); check(); } });
  document.addEventListener("click", function (ev) { if (menu && menu.open && !menu.contains(ev.target)) menu.open = false; });
  document.addEventListener("keydown", function (ev) {
    if (ev.key === "Escape" && menu && menu.open) { menu.open = false; menu.querySelector("summary").focus(); }
  });
})();
