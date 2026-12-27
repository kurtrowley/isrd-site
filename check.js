// The "Check this computer" page (/check/): asks the browser what it can draw with, and says which ISRD simulations are likely
// to run here. Browsers do not report video memory, so every answer is "likely", never a promise.
// The card lists follow the Shuttlecraft's own rules for its first picture (ISRD-shuttlecraft shuttle/src/lib/hardware.js).
(function () {
  var BEST = ["ampere", "lovelace", "blackwell", "rdna-3", "rdna-4"];
  var FAIR = ["pascal", "turing", "rdna-1", "rdna-2", "xe-hpg", "xe2-hpg", "gen-12hp"];
  var NAMES = { pascal: "GTX 10 series", turing: "GTX 16 / RTX 20 series", ampere: "RTX 30 series", lovelace: "RTX 40 series", blackwell: "RTX 50 series",
                "rdna-1": "Radeon RX 5000 series", "rdna-2": "Radeon RX 6000 series", "rdna-3": "Radeon RX 7000 series", "rdna-4": "Radeon RX 9000 series" };
  var btn = document.getElementById("check-run"), out = document.getElementById("check-out");
  if (!btn || !out) return;

  function row(ok, title, text) {
    var li = document.createElement("li"), mark = document.createElement("span"), body = document.createElement("div"), h = document.createElement("strong"), p = document.createElement("span");
    li.className = "check-" + ok; mark.className = "mark"; mark.textContent = ok === "yes" ? "✓" : ok === "maybe" ? "~" : "✕";
    h.textContent = title; p.textContent = text; body.appendChild(h); body.appendChild(p); li.appendChild(mark); li.appendChild(body); return li;
  }

  function webgl2() {
    try {
      var c = document.createElement("canvas"), gl = c.getContext("webgl2");
      if (!gl) return null;
      var ext = gl.getExtension("WEBGL_debug_renderer_info");
      return { renderer: ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : "" };
    } catch (e) { return null; }
  }

  async function webgpu() {
    if (!navigator.gpu) return null;
    try {
      var a = await Promise.race([navigator.gpu.requestAdapter({ powerPreference: "high-performance" }), new Promise(function (ok) { setTimeout(ok, 6000, null); })]);
      if (!a) return { adapter: false };
      var info = a.info || {};
      return { adapter: true, vendor: info.vendor || "", architecture: info.architecture || "", description: info.description || "", fallback: !!(info.isFallbackAdapter || a.isFallbackAdapter) };
    } catch (e) { return { adapter: false }; }
  }

  btn.addEventListener("click", async function () {
    btn.disabled = true; btn.textContent = "Checking…"; out.replaceChildren();
    var mobile = /Android|iPhone|iPad|Mobile/i.test(navigator.userAgent) || (navigator.maxTouchPoints > 1 && /Macintosh/.test(navigator.userAgent));
    var gpu = await webgpu(), gl = webgl2(), list = document.createElement("ul"), note = document.createElement("p");
    list.className = "check-list";
    var lead = document.createElement("p"); lead.innerHTML = "<strong>Prediction for this " + (mobile ? "phone or tablet" : "computer") + ":</strong>"; out.appendChild(lead);
    var card = gpu && gpu.adapter ? (NAMES[gpu.architecture] || [gpu.vendor, gpu.architecture].filter(Boolean).join(" ") || gpu.description) : (gl && gl.renderer) || "";

    list.appendChild(row("yes", "Level 1 · Simple one-page simulations", mobile ? "Expected to run well on this device." : "These run in any modern browser, including this one."));

    if (gpu && gpu.adapter) list.appendChild(row("yes", "Level 2 · 3D visualization simulations", "This browser has WebGPU, so they should run with the full picture."));
    else if (gl && /SwiftShader|llvmpipe|Software|Basic Render/i.test(gl.renderer)) list.appendChild(row("maybe", "Level 2 · 3D visualization simulations", "This browser has WebGL 2 but is drawing without the graphics card, so they would likely be slow here. Turning on graphics acceleration in the browser's settings often fixes this."));
    else if (gl) list.appendChild(row("yes", "Level 2 · 3D visualization simulations", "This browser has WebGL 2, so they should run, with a lighter picture than WebGPU gives."));
    else list.appendChild(row("no", "Level 2 · 3D visualization simulations", "This browser has neither WebGPU nor WebGL 2. A current Chrome, Edge or Safari should have them."));

    var L3 = "Level 3 · First-person adventures, such as the Shuttlecraft";
    var shuttle;
    if (!gpu) shuttle = row("no", L3, "They need WebGPU, which this browser does not offer. Try a current Chrome, Edge or Safari.");
    else if (!gpu.adapter) shuttle = row("no", L3, "The browser has WebGPU but could not use this computer's graphics. Updating the graphics driver, or turning on graphics acceleration in the browser's settings, often fixes this.");
    else if (gpu.fallback) shuttle = row("maybe", L3, "The browser is drawing without the graphics card, so they would likely be very slow here.");
    else if (mobile) shuttle = row("maybe", L3, "This device has WebGPU, so it may draw them at a lighter setting. Flying needs a keyboard, game controller or joystick for now; touch controls are under development.");
    else if (BEST.indexOf(gpu.architecture) >= 0 && !mobile) shuttle = row("yes", L3, "Likely to run with the full high-fidelity picture on this graphics card.");
    else if (FAIR.indexOf(gpu.architecture) >= 0 || gpu.vendor === "apple" || (!gpu.vendor && !mobile)) shuttle = row("yes", L3, "Likely to run, starting at a middle picture setting. The title adjusts the picture to keep the motion smooth.");
    else shuttle = row("maybe", L3, "Likely to run at a lighter picture setting. The title adjusts the picture to this computer.");
    list.appendChild(shuttle);

    note.className = "small muted";
    note.textContent = (card ? "Graphics reported by the browser: " + card + ". " : "") +
      "These are predictions: browsers do not report how much video memory a device has" + (mobile ? ", and phone and tablet results stay predictions until we test them." : ".") + " The full high-fidelity picture is designed for gaming-class graphics cards, and we expect it to need at least 2 GB of video memory.";
    out.appendChild(list); out.appendChild(note);
    btn.disabled = false; btn.textContent = "Check again";
  });
})();
