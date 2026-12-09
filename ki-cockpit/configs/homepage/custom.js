// W7800 GPU- & Lüftersteuerung für das KI-Cockpit (127.0.0.1:8086)
(() => {
  const API_BASE = `${window.location.protocol}//${window.location.hostname}:8086`;
  const PANEL_ID = "w7800-control-panel";
  let busy = false;
  let lastStatus = null;

  function createEl(tag, attrs = {}, text = "") {
    const el = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (k === "class") el.className = v;
      else el.setAttribute(k, v);
    }
    if (text) el.textContent = text;
    return el;
  }

  function buildPanel() {
    if (document.getElementById(PANEL_ID)) return null;

    const panel = createEl("section", { id: PANEL_ID });

    const header = createEl("div", { class: "w7800-header" });
    header.appendChild(createEl("div", { class: "w7800-title" }, "🎛️ W7800 GPU- & Lüftersteuerung"));
    const pills = createEl("div", { class: "w7800-telemetry-pills", id: "w7800-pills" });
    pills.appendChild(createEl("span", { class: "w7800-pill", id: "w7800-pill-power" }, "Power: —"));
    pills.appendChild(createEl("span", { class: "w7800-pill", id: "w7800-pill-temp" }, "Temp: —"));
    pills.appendChild(createEl("span", { class: "w7800-pill", id: "w7800-pill-fan" }, "Lüfter: —"));
    header.appendChild(pills);
    panel.appendChild(header);

    const rows = createEl("div", { class: "w7800-rows" });

    // Row 1: Kombi-Profile
    const rowProf = createEl("div", { class: "w7800-row" });
    rowProf.appendChild(createEl("span", { class: "w7800-label" }, "Kombi-Profil"));
    [
      { id: "daily", label: "🌿 Daily (200W + Auto)" },
      { id: "opencode", label: "⚡ OpenCode (230W + Daemon)", cls: "boost" },
      { id: "performance", label: "🚀 Max Perf (230W + 65%)", cls: "boost" },
    ].forEach((p) => {
      const btn = createEl("button", { class: `w7800-btn ${p.cls || ""}`, "data-profile": p.id }, p.label);
      btn.addEventListener("click", () => sendAction("/profile", { profile: p.id }));
      rowProf.appendChild(btn);
    });
    rows.appendChild(rowProf);

    // Row 2: Power-Limit
    const rowPow = createEl("div", { class: "w7800-row" });
    rowPow.appendChild(createEl("span", { class: "w7800-label" }, "Power-Limit"));
    [
      { watts: 200, label: "200 W (Daily)" },
      { watts: 230, label: "230 W (Boost)", cls: "boost" },
    ].forEach((pw) => {
      const btn = createEl("button", { class: `w7800-btn ${pw.cls || ""}`, "data-watts": String(pw.watts) }, pw.label);
      btn.addEventListener("click", () => sendAction("/power", { watts: pw.watts }));
      rowPow.appendChild(btn);
    });
    rows.appendChild(rowPow);

    // Row 3: Lüfter-Steuerung
    const rowFan = createEl("div", { class: "w7800-row" });
    rowFan.appendChild(createEl("span", { class: "w7800-label" }, "Lüfter-Modus"));
    [
      { preset: "auto", label: "Auto (vBIOS)" },
      { preset: "daemon", label: "Daemon (Kurve)" },
      { preset: "silent", label: "Silent 35%" },
      { preset: "balanced", label: "Balanced 50%" },
      { preset: "performance", label: "Perf 65%" },
      { preset: "max", label: "Max 85%" },
    ].forEach((f) => {
      const btn = createEl("button", { class: "w7800-btn", "data-fan": f.preset }, f.label);
      btn.addEventListener("click", () => sendAction("/fan", { preset: f.preset }));
      rowFan.appendChild(btn);
    });

    const sliderWrap = createEl("div", { class: "w7800-slider-wrap" });
    const slider = createEl("input", {
      type: "range",
      min: "15",
      max: "100",
      value: "50",
      class: "w7800-slider",
      id: "w7800-fan-slider",
      title: "Manuelle Lüfterdrehzahl (15-100%)",
    });
    const sliderVal = createEl("span", { class: "w7800-pill", id: "w7800-slider-val" }, "50%");
    slider.addEventListener("input", () => {
      sliderVal.textContent = `${slider.value}%`;
    });
    slider.addEventListener("change", () => {
      sendAction("/fan", { percent: parseInt(slider.value, 10) });
    });
    sliderWrap.appendChild(slider);
    sliderWrap.appendChild(sliderVal);
    rowFan.appendChild(sliderWrap);

    rows.appendChild(rowFan);
    panel.appendChild(rows);

    panel.appendChild(createEl("div", { class: "w7800-msg", id: "w7800-msg" }, "Verbinde mit W7800 Control-API..."));
    return panel;
  }

  function setMsg(text, isErr = false) {
    const msg = document.getElementById("w7800-msg");
    if (!msg) return;
    msg.textContent = text;
    msg.className = isErr ? "w7800-msg err" : "w7800-msg";
  }

  function setButtonsDisabled(disabled) {
    document.querySelectorAll(`#${PANEL_ID} .w7800-btn`).forEach((b) => {
      b.disabled = disabled;
    });
  }

  function renderStatus(s) {
    lastStatus = s;
    const pPower = document.getElementById("w7800-pill-power");
    const pTemp = document.getElementById("w7800-pill-temp");
    const pFan = document.getElementById("w7800-pill-fan");
    if (!pPower || !pTemp || !pFan) return;

    pPower.textContent = `⚡ ${s.power_avg_w}W / ${s.power_cap_w}W`;
    pTemp.textContent = `🌡️ Hotspot ${s.junc_c}°C · Edge ${s.edge_c}°C · VRAM ${s.vram_c}°C`;
    pFan.textContent = `🌀 ${s.fan_rpm} RPM (${s.pwm_pct}%, ${s.fan_mode})`;

    const slider = document.getElementById("w7800-fan-slider");
    const sliderVal = document.getElementById("w7800-slider-val");
    if (slider && sliderVal && document.activeElement !== slider) {
      slider.value = String(Math.max(15, Math.min(100, s.pwm_pct || 35)));
      sliderVal.textContent = `${slider.value}%`;
    }

    // Highlight active power button
    document.querySelectorAll(`#${PANEL_ID} [data-watts]`).forEach((b) => {
      const w = parseInt(b.getAttribute("data-watts"), 10);
      b.classList.toggle("active", (w === 230 && s.power_cap_w >= 225) || (w === 200 && s.power_cap_w < 225));
    });

    // Highlight active fan mode button
    document.querySelectorAll(`#${PANEL_ID} [data-fan]`).forEach((b) => {
      const preset = b.getAttribute("data-fan");
      let active = false;
      if (preset === "daemon" && s.fan_mode === "daemon") active = true;
      else if (preset === "auto" && s.fan_mode === "auto") active = true;
      else if (s.fan_mode === "manual") {
        if (preset === "silent" && Math.abs(s.pwm_pct - 35) <= 2) active = true;
        if (preset === "balanced" && Math.abs(s.pwm_pct - 50) <= 2) active = true;
        if (preset === "performance" && Math.abs(s.pwm_pct - 65) <= 2) active = true;
        if (preset === "max" && Math.abs(s.pwm_pct - 85) <= 2) active = true;
      }
      b.classList.toggle("active", active);
    });

    // Highlight active combo profile
    document.querySelectorAll(`#${PANEL_ID} [data-profile]`).forEach((b) => {
      const prof = b.getAttribute("data-profile");
      let active = false;
      if (prof === "daily" && s.power_cap_w < 225 && s.fan_mode === "auto") active = true;
      if (prof === "opencode" && s.power_cap_w >= 225 && s.fan_mode === "daemon") active = true;
      if (prof === "performance" && s.power_cap_w >= 225 && s.fan_mode === "manual" && Math.abs(s.pwm_pct - 65) <= 2) active = true;
      b.classList.toggle("active", active);
    });

    if (!s.can_write_pwm) {
      setMsg("⚠️ pwm1 ohne Schreibrechte: einmalig 'sudo /home/clemi/Projekte/LLM/scripts/gpu-fan-control.sh install-udev' ausführen.", true);
    } else if (s.error) {
      setMsg(`Fehler: ${s.error}`, true);
    } else {
      setMsg(`Bereit · Rootless aktiv · Modus: ${s.power_cap_w >= 225 ? "230W Boost" : "200W Daily"} / ${s.fan_mode}`);
    }
  }

  async function fetchStatus() {
    if (busy) return;
    try {
      const resp = await fetch(`${API_BASE}/status`, { cache: "no-store" });
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      const data = await resp.json();
      renderStatus(data);
    } catch (err) {
      setMsg(`W7800 Control-API (${API_BASE}) nicht erreichbar — starte ./ki-cockpit/scripts/start.sh`, true);
    }
  }

  async function sendAction(path, payload) {
    if (busy) return;
    busy = true;
    setButtonsDisabled(true);
    setMsg("Wende Einstellung an...");
    try {
      const resp = await fetch(`${API_BASE}${path}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await resp.json();
      renderStatus(data);
    } catch (err) {
      setMsg(`Aktion fehlgeschlagen: ${err.message}`, true);
    } finally {
      busy = false;
      setButtonsDisabled(false);
    }
  }

  function tryMount() {
    if (document.getElementById(PANEL_ID)) return true;
    const target =
      document.querySelector("#information-widgets") ||
      document.querySelector("main .container") ||
      document.querySelector("main") ||
      document.querySelector("#__next");
    if (!target) return false;
    const panel = buildPanel();
    if (!panel) return true;
    if (target.id === "information-widgets" && target.parentElement) {
      target.parentElement.insertBefore(panel, target.nextSibling);
    } else {
      target.prepend(panel);
    }
    fetchStatus();
    setInterval(fetchStatus, 3000);
    return true;
  }

  const observer = new MutationObserver(() => {
    if (tryMount()) observer.disconnect();
  });

  if (!tryMount()) {
    observer.observe(document.documentElement, { childList: true, subtree: true });
  }
})();
