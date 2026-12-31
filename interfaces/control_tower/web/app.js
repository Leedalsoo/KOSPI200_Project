/**
 * Project200 Control Tower ??Frontend Controller
 * Backend DTO projection only; the frontend renders server-provided state.
 */
document.addEventListener("DOMContentLoaded", () => {
  const storedTab = localStorage.getItem("p200:lastTab");
  const blockedTabs = new Set(["paper", "live"]);
  let currentTab = storedTab && !blockedTabs.has(storedTab) && document.querySelector(`.tab-btn[data-tab="${storedTab}"]:not(:disabled)`) ? storedTab : "virtual_exchange";
  let pollInFlight = false;
  const pollIntervalMs = 2000;

  const tabButtons = document.querySelectorAll(".tab-btn");
  const panels = document.querySelectorAll(".env-panel");
  const activeEnvBadge = document.getElementById("active-env-badge");
  const systemTimeEl = document.getElementById("system-time");
  const safetyDot = document.querySelector(".indicator-dot");
  const safetyText = document.getElementById("safety-text");
  const panicHaltBtn = document.getElementById("btn-panic-halt");
  const dockEnvName = document.getElementById("dock-env-name");
  const auditLogBox = document.getElementById("audit-log-box");
  const strategySelect = document.getElementById("strategy-select");
  const scenarioSelect = document.getElementById("scenario-select");
  const runIdInput = document.getElementById("run-id");
  const runStatus = document.getElementById("run-status");
  const runCreateBtn = document.getElementById("run-create");
  const runStartBtn = document.getElementById("run-start");
  const runStopBtn = document.getElementById("run-stop");
  const runReplayBtn = document.getElementById("run-replay");
  const runControlPanel = document.getElementById("run-control-panel");
  const runControlScope = document.getElementById("run-control-scope");
  const virtualTestArmBtn = document.getElementById("virtual-test-arm");
  const virtualTestStartBtn = document.getElementById("virtual-test-start");
  const virtualTestPauseBtn = document.getElementById("virtual-test-pause");
  const virtualTestResumeBtn = document.getElementById("virtual-test-resume");
  const virtualTestAdvanceBtn = document.getElementById("virtual-test-advance");
  const virtualTestHaltBtn = document.getElementById("virtual-test-halt");
  const virtualTestBatchSize = document.getElementById("virtual-test-batch-size");
  const virtualTestSpeed = document.getElementById("virtual-test-speed");
  const virtualTestPlayBtn = document.getElementById("virtual-test-play");
  const virtualTestStatus = document.getElementById("virtual-test-status");
  const virtualTestReadModel = document.getElementById("virtual-test-read-model");
  let currentRunActive = false;
  let virtualTestModel = null;
  let autoPlayTimer = null;
  let autoPlayInFlight = false;
  let autoPlayWanted = false;

  const tabNames = {
    high_speed: "High-Speed Test",
    virtual_exchange: "가상거래소 (Virtual Market)",
    virtual_broker: "가상증권사 (Virtual Broker)",
    option_program: "옵션프로그램 (Option Program)",
    validation_evidence: "검증 근거",
    paper: "모의투자 (KIS Paper)",
    live: "\uc2e4\ud22c\uc790 (KIS Live)",
  };

  const escapeHtml = (value) => String(value ?? "?")
    .replaceAll("&", "&amp;").replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;").replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");

  const numberText = (value, digits = 2) => {
    if (value === null || value === undefined || value === "") return "?";
    const n = Number(value);
    return Number.isFinite(n) ? n.toLocaleString("ko-KR", { minimumFractionDigits: digits, maximumFractionDigits: digits }) : "?";
  };

  const moneyText = (value) => {
    if (value === null || value === undefined) return "?";
    const n = Number(value);
    if (!Number.isFinite(n)) return "?";
    return `${n >= 0 ? "+" : "-"}₩${Math.abs(n).toLocaleString("ko-KR", { maximumFractionDigits: 0 })}`;
  };

  function setPanelLoading(panel, loading) {
    panel?.classList.toggle("is-loading", loading);
  }

  function setConnectionMessage(panelId, message) {
    const panel = document.getElementById(panelId);
    if (!panel) return;
    let box = panel.querySelector(".ui-error-message");
    if (!box) {
      box = document.createElement("div");
      box.className = "ui-error-message";
      panel.prepend(box);
    }
    if (!message) { box.remove(); return; }
    box.textContent = message;
  }

  async function apiFetch(url, options = {}) {
    const res = await fetch(url, { cache: "no-store", ...options });
    let data = null;
    try { data = await res.json(); } catch (_) { /* non-JSON response */ }
    if (!res.ok) {
      const message = data?.error || data?.message || `HTTP ${res.status}`;
      throw new Error(message);
    }
    return data;
  }

  async function refreshRunControls() {
    try {
      const [strategies, scenarios, run] = await Promise.all([
        apiFetch("/api/strategies"), apiFetch("/api/scenarios"), apiFetch("/api/run")
      ]);
      let virtualTest = null;
      try { virtualTest = await apiFetch("/api/virtual-test"); } catch (_) { virtualTest = null; }
      currentRunActive = run.active === true && String(run.environment || "").toLowerCase() === "virtual";
      virtualTestModel = virtualTest;
      if (strategySelect && !strategySelect.options.length) {
        (strategies.strategies || []).forEach((x) => {
          const o=document.createElement("option"); o.value=`${x.strategy_id}:${x.version}`; o.textContent=`${x.strategy_id} v${x.version}`; strategySelect.appendChild(o);
        });
      }
      if (scenarioSelect && !scenarioSelect.options.length) {
        (scenarios.available_scenarios || []).forEach((x) => { const o=document.createElement("option"); o.value=x; o.textContent=x; scenarioSelect.appendChild(o); });
      }
      if (scenarioSelect && scenarios.active_scenario && [...scenarioSelect.options].some((option) => option.value === scenarios.active_scenario)) {
        scenarioSelect.value = scenarios.active_scenario;
      }
      if (runStatus) runStatus.textContent = `RUN: ${run.run_id || "?"} / ${run.runtime_state || "STOPPED"}`;
      const readModel = document.getElementById("run-read-model");
      if (readModel) readModel.textContent = JSON.stringify({run_id: run.run_id, runtime_state: run.runtime_state, historical_source: run.historical_source, last_replay_tick: run.last_replay_tick, account: run.account, position: run.position, margin: run.margin, pnl: run.pnl, execution_reports: run.execution_reports}, null, 2);
      renderVirtualTest(virtualTest);
    } catch (error) { addAuditLog(`[RUN] control read failed: ${error.message}`, "error"); }
  }

  async function runAction(action) {
    try { const data=await apiFetch("/api/run/action", {method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({action})}); addAuditLog(`[RUN] ${action} completed`); refreshRunControls(); return data; }
    catch(error) { addAuditLog(`[RUN] ${action} failed: ${error.message}`, "error"); alert(error.message); }
  }

  function renderVirtualTest(data) {
    if (!virtualTestStatus || !virtualTestReadModel) return;
    if (!data) {
      virtualTestStatus.textContent = "VIRTUAL TEST UNAVAILABLE";
      virtualTestReadModel.textContent = "Create or select an active Virtual run. Historical-store runs cannot use this synthetic feed.";
      [virtualTestArmBtn, virtualTestStartBtn, virtualTestPauseBtn, virtualTestResumeBtn, virtualTestAdvanceBtn, virtualTestHaltBtn].forEach((button) => { if (button) button.disabled = true; });
      return;
    }
    virtualTestModel = data;
    const state = String(data.state || "UNKNOWN").toUpperCase();
    const singleStrategy = Array.isArray(data.selected_strategies) && data.selected_strategies.length === 1;
    const strategyLabel = singleStrategy ? `${data.selected_strategies[0].strategy_id} v${data.selected_strategies[0].version}` : "NO STRATEGY SELECTED — create one-strategy run";
    virtualTestStatus.textContent = `${state} · ${Number(data.processed_ticks || 0).toLocaleString("ko-KR")} ticks · ${strategyLabel}`;
    virtualTestReadModel.textContent = JSON.stringify({
      run_id: data.run_id, environment: data.environment, runtime_state: data.runtime_state,
      state: data.state, scenario: data.scenario, available_scenarios: data.available_scenarios,
      processed_ticks: data.processed_ticks, kill_switch: data.kill_switch, blocked_reason: data.blocked_reason,
      market_data_provenance: data.market_data_provenance, feed_source: data.feed_source,
      feed_dataset_scope: data.feed_dataset_scope, scenario_seed: data.scenario_seed,
      instrument_identity_source: data.instrument_identity_source,
      execution_scope: data.execution_scope, last_tick: data.last_tick, runtime_result: data.runtime_result,
    }, null, 2);
    const runtimeReady = String(data.runtime_state || "").toUpperCase() === "RUNNING";
    if (virtualTestArmBtn) virtualTestArmBtn.disabled = !currentRunActive || !singleStrategy || state !== "READY" || data.kill_switch !== true;
    if (virtualTestStartBtn) virtualTestStartBtn.disabled = !currentRunActive || !singleStrategy || !runtimeReady || state !== "READY" || data.kill_switch !== false;
    if (virtualTestPauseBtn) virtualTestPauseBtn.disabled = state !== "RUNNING";
    if (virtualTestResumeBtn) virtualTestResumeBtn.disabled = state !== "PAUSED" || !runtimeReady;
    if (virtualTestAdvanceBtn) virtualTestAdvanceBtn.disabled = !singleStrategy || !runtimeReady || !["RUNNING", "PAUSED"].includes(state);
    if (virtualTestPlayBtn) {
      virtualTestPlayBtn.disabled = !singleStrategy || !runtimeReady || state !== "RUNNING";
      virtualTestPlayBtn.textContent = autoPlayTimer ? "STOP AUTO" : "AUTO PLAY";
    }
    if (virtualTestBatchSize) virtualTestBatchSize.disabled = !singleStrategy || !runtimeReady || !["RUNNING", "PAUSED"].includes(state);
    if (virtualTestSpeed) virtualTestSpeed.disabled = !singleStrategy || !runtimeReady || state !== "RUNNING";
    if (virtualTestHaltBtn) virtualTestHaltBtn.disabled = !["READY", "RUNNING", "PAUSED"].includes(state) || data.kill_switch === true;
    if (["HALTED", "FINISHED", "READY"].includes(state)) stopAutoPlay();
  }

  function stopAutoPlay({ preserveIntent = false } = {}) {
    if (autoPlayTimer !== null) clearInterval(autoPlayTimer);
    autoPlayTimer = null;
    autoPlayInFlight = false;
    if (!preserveIntent) autoPlayWanted = false;
    if (virtualTestPlayBtn) virtualTestPlayBtn.textContent = "AUTO PLAY";
  }

  function startAutoPlay() {
    if (autoPlayTimer !== null || virtualTestModel?.state !== "RUNNING") return;
    autoPlayWanted = true;
    const interval = Math.max(250, Math.min(5000, Number(virtualTestSpeed?.value || 1000)));
    autoPlayTimer = setInterval(async () => {
      if (autoPlayInFlight) return;
      autoPlayInFlight = true;
      const result = await virtualTestAction("ADVANCE", { count: Number(virtualTestBatchSize?.value || 1) }, { refresh: false });
      autoPlayInFlight = false;
      if (!result || result.state !== "RUNNING") stopAutoPlay();
    }, interval);
    if (virtualTestPlayBtn) virtualTestPlayBtn.textContent = "STOP AUTO";
  }

  async function virtualTestAction(action, extra = {}, { refresh = true } = {}) {
    try {
      const data = await apiFetch("/api/virtual-test/action", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ action, ...extra }),
      });
      addAuditLog(`[VIRTUAL TEST] ${action} completed`);
      if (data.virtual_test) renderVirtualTest(data.virtual_test);
      if (refresh) await refreshRunControls();
      return data.virtual_test;
    } catch (error) {
      addAuditLog(`[VIRTUAL TEST] ${action} blocked: ${error.message}`, "error");
      if (virtualTestReadModel) virtualTestReadModel.textContent = `ACTION_BLOCKED: ${error.message}`;
      if (refresh) await refreshRunControls();
      return null;
    }
  }

  virtualTestArmBtn?.addEventListener("click", () => virtualTestAction("ARM"));
  virtualTestStartBtn?.addEventListener("click", () => virtualTestAction("START"));
  virtualTestPauseBtn?.addEventListener("click", async () => {
    const resumeAuto = autoPlayTimer !== null || autoPlayWanted;
    stopAutoPlay({ preserveIntent: resumeAuto });
    autoPlayWanted = resumeAuto;
    await virtualTestAction("PAUSE");
  });
  virtualTestResumeBtn?.addEventListener("click", async () => {
    const result = await virtualTestAction("RESUME");
    if (result && autoPlayWanted) startAutoPlay();
  });
  virtualTestAdvanceBtn?.addEventListener("click", () => virtualTestAction("ADVANCE", { count: Number(virtualTestBatchSize?.value || 1) }));
  virtualTestPlayBtn?.addEventListener("click", () => {
    if (autoPlayTimer !== null) stopAutoPlay();
    else startAutoPlay();
  });
  virtualTestSpeed?.addEventListener("change", () => {
    if (autoPlayTimer !== null) {
      stopAutoPlay({ preserveIntent: true });
      startAutoPlay();
    }
  });
  virtualTestHaltBtn?.addEventListener("click", () => {
    stopAutoPlay();
    virtualTestAction("KILL_SWITCH", { reason: "UI_SYNTHETIC_FEED_HALT" });
  });
  scenarioSelect?.addEventListener("change", () => {
    if (currentRunActive && virtualTestModel?.state === "READY" && Number(virtualTestModel?.processed_ticks || 0) === 0) {
      virtualTestAction("SET_SCENARIO", { scenario: scenarioSelect.value });
    }
  });

  // Strategy activation and entry/exit flags are observation-only in A19.
  runCreateBtn?.addEventListener("click", async () => {
    stopAutoPlay();
    const key=(strategySelect?.value || "").split(":");
    if (!runIdInput?.value.trim() || key.length !== 2) return alert("Run ID\uc640 Strategy\ub97c \uc120\ud0dd\ud574 \uc8fc\uc138\uc694.");
    try { await apiFetch("/api/run", {method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({run_id:runIdInput.value.trim(),environment:"virtual",scenario:scenarioSelect?.value || null,strategy_keys:[[key[0],key[1]]]})}); refreshRunControls(); }
    catch(error) { alert(`RUN \uc0dd\uc131 \uc2e4\ud328: ${error.message}`); }
  });
  runStartBtn?.addEventListener("click", () => { stopAutoPlay(); runAction("START"); });
  runStopBtn?.addEventListener("click", () => { stopAutoPlay(); runAction("STOP"); });
  runReplayBtn?.addEventListener("click", () => runAction("REPLAY"));

  tabButtons.forEach((btn) => {
    btn.addEventListener("click", () => switchTab(btn.dataset.tab));
    btn.addEventListener("dragstart", (event) => { event.dataTransfer.setData("text/plain", btn.dataset.tab); });
    btn.addEventListener("dragover", (event) => event.preventDefault());
    btn.addEventListener("drop", (event) => {
      event.preventDefault();
      const sourceId = event.dataTransfer.getData("text/plain");
      const source = document.querySelector(`.tab-btn[data-tab="${sourceId}"]`);
      if (source && source !== btn) {
        btn.parentNode.insertBefore(source, btn);
        localStorage.setItem("p200:tabOrder", JSON.stringify([...document.querySelectorAll(".tab-btn")].map((x) => x.dataset.tab)));
      }
    });
  });

  function switchTab(tabId) {
    if (!tabNames[tabId] || blockedTabs.has(tabId)) return;
    currentTab = tabId;
    localStorage.setItem("p200:lastTab", tabId);
    tabButtons.forEach((btn) => btn.setAttribute("aria-selected", String(btn.dataset.tab === tabId)));
    const virtualOnly = tabId === "virtual_exchange" || tabId === "virtual_broker" || tabId === "option_program";
    runControlPanel?.classList.toggle("is-hidden", !virtualOnly);
    if (runControlScope) runControlScope.textContent = virtualOnly ? "VIRTUAL ONLY" : "CONTROL DISABLED";
    tabButtons.forEach((btn) => btn.classList.toggle("active", btn.dataset.tab === tabId));
    panels.forEach((panel) => panel.classList.toggle("active", panel.id === `panel-${tabId}`));
    if (activeEnvBadge) activeEnvBadge.textContent = tabNames[tabId];
    if (dockEnvName) dockEnvName.textContent = tabNames[tabId];

    if (tabId !== "validation_evidence") apiFetch("/api/active_tab", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ tab_id: tabId }),
    }).catch((error) => addAuditLog(`[UI] \ud0ed \uc804\ud658 \uc2e4\ud328: ${error.message}`, "error"));

    fetchTabDetail(tabId);
  }

  // Kill-switch state is display-only; no safety-switch action is exposed in A19.

  function updateSafetyState(killSwitchActive, runtimeState) {
    const active = killSwitchActive === true;
    safetyDot?.classList.toggle("dot-safe", active);
    safetyDot?.classList.toggle("dot-danger", !active);
    if (safetyText) {
      safetyText.textContent = active ? "FAIL-SAFE ENGAGED" : `ARMED / ${runtimeState || "UNKNOWN"}`;
    }
  }

  async function fetchSummary() {
    try {
      const data = await apiFetch("/api/status");
      if (data.system_time && systemTimeEl) systemTimeEl.textContent = data.system_time;
      updateSafetyState(data.kill_switch_global, data.runtime_state);
      data.tabs?.forEach((tab) => {
        const btn = document.getElementById(`tab-${tab.tab_id}`);
        const pill = btn?.querySelector(".tab-status-pill");
        if (pill) {
          pill.textContent = tab.status || "UNKNOWN";
          pill.className = `tab-status-pill ${statusClass(tab.status)}`;
          pill.title = tab.connection || "";
        }
      });
    } catch (error) {
      addAuditLog(`[STATUS] \uc0c1\ud0dc \uc870\ud68c \uc2e4\ud328: ${error.message}`, "error");
      setConnectionMessage(`panel-${currentTab}`, `\uc0c1\ud0dc \uc870\ud68c \uc2e4\ud328: ${error.message}`);
    }
  }

  function statusClass(status) {
    const value = String(status || "").toUpperCase();
    if (["OPEN", "RUNNING", "OPERATIONAL", "CONNECTED"].includes(value)) return "status-running";
    if (["READY", "STOPPED", "DISCONNECTED", "NOT_INITIALIZED"].includes(value)) return "status-stopped";
    return "status-blocked";
  }

  async function fetchTabDetail(tabId) {
    const panel = document.getElementById(`panel-${tabId}`);
    setPanelLoading(panel, true);
    try {
      const data = tabId === "validation_evidence"
        ? await apiFetch("/api/validation/evidence")
        : await apiFetch(`/api/environment/${encodeURIComponent(tabId)}`);
      const userParameters = tabId === "validation_evidence"
        ? await apiFetch("/api/user-parameters")
        : null;
      const stage12Evidence = tabId === "validation_evidence"
        ? await apiFetch("/api/validation/stage12-runtime")
        : null;
      const stage13PortfolioEvidence = tabId === "validation_evidence"
        ? await apiFetch("/api/validation/stage13-portfolio")
        : null;
      setConnectionMessage(`panel-${tabId}`, "");
      if (tabId === "validation_evidence") {
        renderValidationEvidence(data, userParameters);
        renderStage12RuntimeEvidence(stage12Evidence);
        renderStage13PortfolioEvidence(stage13PortfolioEvidence);
      }
      else if (tabId === "virtual_exchange") renderVirtualExchange(data);
      else if (tabId === "virtual_broker") renderVirtualBroker(data);
      else if (tabId === "option_program") {
        const controlModel = await apiFetch("/api/strategies");
        renderOptionProgram(data, controlModel);
        await renderCurrentVerification();
      }
      else if (tabId === "high_speed") renderHighSpeed(data);
      else if (tabId === "paper") renderPaper(data);
      else if (tabId === "live") renderLive(data);
      (data.audit_logs || []).slice(-3).forEach((log) => addAuditLog(`[${tabId.toUpperCase()}] ${log}`));
    } catch (error) {
      setConnectionMessage(`panel-${tabId}`, `\uc5f0\uacb0 \uc0c1\ud0dc \uc870\ud68c \uc2e4\ud328: ${error.message}`);
      addAuditLog(`[${tabId.toUpperCase()}] \uc5f0\uacb0 \uc0c1\ud0dc \uc870\ud68c \uc2e4\ud328: ${error.message}`, "error");
    } finally {
      setPanelLoading(panel, false);
    }
  }

  function setText(id, value) {
    const el = document.getElementById(id);
    if (el) el.textContent = value;
  }

  function renderAppliedRiskLimits(readModel) {
    const target = document.getElementById("ve-applied-limits");
    if (!target) return;
    const parameters = Array.isArray(readModel?.parameters) ? readModel.parameters : [];
    const bySuffix = (suffix) => parameters.find((item) => String(item.path || "").endsWith(suffix));
    const orderQty = bySuffix("GLOBAL.max_order_qty");
    const marginRisk = bySuffix("GLOBAL.max_margin_utilization_ratio__riskcfg");
    const marginCode = bySuffix("GLOBAL.max_margin_utilization_ratio__code");
    const s8Margin = bySuffix("S8.MACRO_HEDGE_MARGIN_LIMIT");
    const orderValue = orderQty?.value;
    const riskMarginValue = Number(marginRisk?.value);
    const codeMarginValue = Number(marginCode?.value);
    const aliasesMatch = Number.isFinite(riskMarginValue) && riskMarginValue === codeMarginValue;
    const applied = orderValue === 1 && riskMarginValue === 0.5 && codeMarginValue === 0.5 && aliasesMatch;
    const row = (label, value, note) => `<div class="ve-list-row"><b>${escapeHtml(label)}</b><span>${escapeHtml(String(value ?? "NOT_PROVIDED"))}</span><small>${escapeHtml(note)}</small></div>`;
    target.innerHTML = [
      `<div class="ve-list-row"><b>GLOBAL RISK LIMITS</b><span class="status-badge ${applied ? "badge-neutral" : "badge-blocked"}">${applied ? "APPLIED" : "MISMATCH / NOT_PROVIDED"}</span><small>Read-only display from USER_PARAMETERS read model. No controls or write path.</small></div>`,
      row("max_order_qty", orderValue == null ? "NOT_PROVIDED" : `${orderValue} per order`, `editable=${orderQty?.editable === true ? "true" : "false"}; source=${orderQty?.source || "NOT_PROVIDED"}`),
      row("max_margin_utilization_ratio", Number.isFinite(riskMarginValue) ? riskMarginValue.toFixed(2) : "NOT_PROVIDED", `riskcfg=${marginRisk?.value ?? "?"}; code=${marginCode?.value ?? "?"}; aliases=${aliasesMatch ? "MATCH" : "MISMATCH"}`),
      row("S8 strategy-local threshold (not global cap)", s8Margin?.value ?? "NOT_PROVIDED", "The global RiskEngine cap remains authoritative at 0.50."),
    ].join("");
  }

  function renderValidationEvidence(data, userParameters = null) {
    const grid = document.getElementById("ve-strategy-grid");
    if (!grid) return;
    setText("ve-registry-integrity", data.registry_integrity || "NOT_PROVIDED");
    setText("ve-generated-head", data.generated_head || "NOT_PROVIDED");
    setText("ve-current-head", data.current_head || "NOT_PROVIDED");
    setText("ve-head-relation", data.head_relation || "STALE");
    setText("ve-stale-count", data.stale_evidence_count ?? "?");
    const facts = data.global_facts || {};
    setText("ve-capital-entry", `${facts.account_capital_krw == null ? "null" : numberText(facts.account_capital_krw, 0)} / ${facts.new_entries_allowed ?? 0}`);
    const connectivity = data.parameter_connectivity || {};
    setText("ve-param-connectivity", `CONNECTED ${connectivity.CONNECTED ?? "?"} · FILE_ONLY ${connectivity.FILE_ONLY ?? "?"} · LOCAL_ONLY ${connectivity.LOCAL_ONLY ?? "?"} parameters; sync groups mapped ${connectivity.sync_groups?.mapped ?? "?"}, blocked ${connectivity.sync_groups?.blocked ?? "?"}, local-only ${connectivity.sync_groups?.local_only ?? "?"}. Code usage traced without sensitivity tests: ${connectivity.code_usage_traced_without_sensitivity_test ?? "?"}; code impact unverified: ${connectivity.code_impact_unverified ?? "?"}; sensitivity tests mapped: ${connectivity.connected_sensitivity_test_count ?? 0}.`);
    renderAppliedRiskLimits(userParameters);
    const stale = data.stale === true || data.status === "STALE" || data.status === "NOT_PROVIDED";
    const staleBadge = document.getElementById("ve-stale-badge");
    if (staleBadge) {
      staleBadge.textContent = stale ? "STALE" : "CURRENT";
      staleBadge.className = `status-badge ${stale ? "badge-blocked" : "badge-neutral"}`;
    }
    const tabStatus = document.getElementById("validation-evidence-tab-status");
    if (tabStatus) {
      tabStatus.textContent = stale ? "STALE" : "CURRENT";
      tabStatus.className = `tab-status-pill ${stale ? "status-blocked" : "status-stopped"}`;
    }
    const strategies = data.strategies || {};
    grid.innerHTML = Object.entries(strategies).map(([sid, item]) => {
      const s2 = item.synthetic_stage2 || {};
      const s3 = item.synthetic_stage3 || {};
      const s4 = item.synthetic_stage4 || {};
      const real = item.real_preserved || {};
      const pnl = item.pnl_sample || {};
      const evidence = Array.isArray(item.evidence) ? item.evidence : [];
      const evidenceHtml = evidence.map((entry) => {
        const href = "https://github.com/Leedalsoo/KOSPI200_Project/blob/Project200/" +
          String(entry.path || "").split("/").map(encodeURIComponent).join("/");
        return `
          <div class="ve-evidence-row">
            <b>${escapeHtml(entry.kind || "evidence")}</b> <a href="${escapeHtml(href)}" target="_blank" rel="noopener noreferrer">${escapeHtml(entry.path || "NOT_PROVIDED")}</a>
            <small>HEAD: ${escapeHtml(entry.run_head || "UNVERIFIED")} · SHA-256: ${escapeHtml(entry.sha256 || "NOT_PROVIDED")} · ${escapeHtml(entry.verification || "UNVERIFIED")}</small>
          </div>`;
      }).join("");
      const blockingDefects = (data.defects || []).filter((defect) => (defect.affected_strategies || []).includes(sid));
      const rt = pnl.completed_round_trips == null ? "NOT_PROVIDED" : String(pnl.completed_round_trips);
      return `
        <article class="card ve-strategy-card">
          <div class="card-header"><h3>${escapeHtml(sid)}</h3><span class="status-badge badge-blocked">SYNTHETIC</span></div>
          <div class="card-body">
            <div class="ve-verdict-row"><span>Stage 2 · SYNTHETIC</span><b>${escapeHtml(s2.verdict || "NOT_PROVIDED")}</b></div>
            <div class="ve-verdict-row"><span>Stage 3 · SYNTHETIC</span><b>${escapeHtml(s3.verdict || "NOT_PROVIDED")}</b></div>
            <div class="ve-verdict-row"><span>Stage 4 · SYNTHETIC_ACCOUNT</span><b>${escapeHtml(s4.verdict || "NOT_PROVIDED")}</b></div>
            <div class="ve-verdict-row"><span>REAL_PRESERVED</span><b>${escapeHtml(real.verdict || "NOT_PROVIDED")}</b></div>
            <div class="ve-verdict-row"><span>SYNTHETIC round trips</span><b>${escapeHtml(rt)}/30 · PSB_UNVERIFIED</b></div>
            <div class="ve-verdict-row"><span>User decision</span><b>${escapeHtml(item.user_decision_status || "UNVERIFIED")}</b></div>
            <div class="ve-verdict-row"><span>Parameter IDs</span><b>${Array.isArray(item.parameter_ids) ? item.parameter_ids.length : 0}</b></div>
            <div class="ve-verdict-row"><span>Parameter revalidation</span><b>${escapeHtml(item.parameter_revalidation_status || "CURRENT")}</b></div>
            <div class="ve-verdict-row"><span>Blocking defects</span><b>${blockingDefects.length ? blockingDefects.map((defect) => escapeHtml(defect.id)).join(", ") : "NONE_RECORDED"}</b></div>
            <details class="ve-evidence-details"><summary>Evidence paths / HEAD / SHA (${evidence.length})</summary>${evidenceHtml || '<div class="ve-evidence-row">NOT_PROVIDED</div>'}</details>
          </div>
        </article>`;
    }).join("") || '<div class="empty-state">NOT_PROVIDED</div>';

    const defects = Array.isArray(data.defects) ? data.defects : [];
    const defectRoot = document.getElementById("ve-defect-list");
    if (defectRoot) defectRoot.innerHTML = defects.map((item) => `
      <div class="ve-list-row"><b>${escapeHtml(item.id)} · ${escapeHtml(item.severity)}</b><span>${escapeHtml(item.status)}</span><small>${escapeHtml(item.description)}</small></div>`).join("") || '<div class="empty-state">NOT_PROVIDED</div>';

    const mismatches = Array.isArray(data.open_mismatches) ? data.open_mismatches : [];
    const mismatchRoot = document.getElementById("ve-mismatch-list");
    if (mismatchRoot) mismatchRoot.innerHTML = mismatches.map((item) => `
      <div class="ve-list-row"><b>${escapeHtml(item.id)} · ${escapeHtml(item.strategy)} · ${escapeHtml(item.field)}</b>
      <span>${escapeHtml((item.observed_values || []).join(" vs "))}</span><small>${escapeHtml(item.recommendation || "UNVERIFIED")}</small></div>`).join("") || '<div class="empty-state">NOT_PROVIDED</div>';

    const gates = data.gates || {};
    const pytest = facts.last_full_pytest || {};
    const skipPath = String(pytest.skip_audit_report || "");
    const skipUrl = skipPath ? "https://github.com/Leedalsoo/KOSPI200_Project/blob/Project200/" + skipPath.split("/").map(encodeURIComponent).join("/") : "";
    const parameterReportPath = String(facts.parameter_connectivity_report?.path || "");
    const parameterReportUrl = parameterReportPath ? "https://github.com/Leedalsoo/KOSPI200_Project/blob/Project200/" + parameterReportPath.split("/").map(encodeURIComponent).join("/") : "";
    const runtimeReportPath = String(facts.single_runtime_natural_signal?.report_path || "");
    const runtimeReportUrl = runtimeReportPath ? "https://github.com/Leedalsoo/KOSPI200_Project/blob/Project200/" + runtimeReportPath.split("/").map(encodeURIComponent).join("/") : "";
    const gateRoot = document.getElementById("ve-gate-list");
    if (gateRoot) gateRoot.innerHTML = [
      ["Stage 5", gates.stage5?.status || "NOT_PROVIDED"],
      ["Stage 7", gates.stage7?.status || "NOT_PROVIDED"],
      ["Independent review", gates.independent_review?.status || "NOT_PROVIDED"],
      ["Account capital", facts.account_capital_krw == null ? "null" : String(facts.account_capital_krw)],
      ["New entries allowed", String(facts.new_entries_allowed ?? 0)],
      ["Operational config mutated", String(facts.operational_config_mutated ?? "NOT_PROVIDED")],
      ["Single runtime natural signal", `${facts.single_runtime_natural_signal?.verdict || "PLUMBING_ONLY"} · ${facts.single_runtime_natural_signal?.completed_shared_strategies ?? 0}/${facts.single_runtime_natural_signal?.target_shared_strategies ?? 8}`],
      ["Market-day soak", facts.single_runtime_natural_signal?.market_day_soak || "BLOCKED_DATA_INSUFFICIENT"],
      ["Full pytest", `${pytest.passed ?? "?"} passed / ${pytest.failed ?? "?"} failed / ${pytest.skipped ?? "?"} skipped`],
      ["Fixture restore", `${pytest.fixture_copied ?? "?"}/${pytest.fixture_expected ?? "?"} SHA-verified; absent ${(pytest.fixture_absent || []).length}; mismatch ${(pytest.fixture_sha_mismatch || []).length}`],
    ].map(([label, value]) => `<div class="ve-list-row"><b>${escapeHtml(label)}</b><span>${escapeHtml(value)}</span></div>`).join("") +
      `<div class="ve-list-row"><b>Skip audit</b><span>${skipUrl ? `<a href="${escapeHtml(skipUrl)}" target="_blank" rel="noopener noreferrer">Open test names and reasons</a>` : "NOT_PROVIDED"}</span></div>` +
      `<div class="ve-list-row"><b>Parameter connectivity report</b><span>${parameterReportUrl ? `<a href="${escapeHtml(parameterReportUrl)}" target="_blank" rel="noopener noreferrer">Open U4–U5 report</a>` : "NOT_PROVIDED"}</span></div>` +
      `<div class="ve-list-row"><b>Single runtime gap report</b><span>${runtimeReportUrl ? `<a href="${escapeHtml(runtimeReportUrl)}" target="_blank" rel="noopener noreferrer">Open U7 report</a>` : "NOT_PROVIDED"}</span></div>`;
  }

  function renderStage12RuntimeEvidence(data) {
    const body = document.getElementById("ve-stage12-runtime-rows");
    if (!body) return;
    if (!data || !Array.isArray(data.strategies)) {
      body.innerHTML = '<tr><td colspan="7" class="text-muted">STAGE12_EVIDENCE_UNAVAILABLE</td></tr>';
      return;
    }
    setText("ve-stage12-head", data.current_head || "NOT_PROVIDED");
    setText("ve-stage12-portfolio", data.all_nine_portfolio || "NOT RUN");
    setText("ve-stage12-capital", `${data.capital_sweep || "NOT RUN"} / ${data.strategy_ranking || "NOT RUN"}`);
    const rows = data.strategies.map((item) => {
      const metrics = item.metrics || {};
      const terminal = item.terminal || {};
      const status = String(item.status || "UNVERIFIED");
      const statusClass = status.includes("BLOCKED") || status.includes("INVALID") ? "blocked" : (status.includes("PASS") ? "observed" : "neutral");
      const signals = metrics.signals == null ? "—" : String(metrics.signals);
      const decisions = metrics.decisions == null ? "—" : String(metrics.decisions);
      const routed = metrics.routed ?? metrics.orders ?? "—";
      const fills = metrics.fills ?? metrics.execution_reports ?? "—";
      const terminalText = terminal.flat === true
        ? "FLAT"
        : [terminal.open_lots == null ? null : `open ${terminal.open_lots}`, terminal.pending_legs == null ? null : `pending ${terminal.pending_legs}`, terminal.pending_retries == null ? null : `retries ${terminal.pending_retries}`].filter(Boolean).join(" · ") || "NOT REPORTED";
      const evidence = item.evidence || {};
      const href = evidence.path
        ? "https://github.com/Leedalsoo/KOSPI200_Project/blob/Project200/" + String(evidence.path).split("/").map(encodeURIComponent).join("/")
        : "";
      const evidenceCell = href
        ? `<a href="${escapeHtml(href)}" target="_blank" rel="noopener noreferrer">Open report</a><small>${escapeHtml(evidence.verification || "UNVERIFIED")} · SHA ${escapeHtml((evidence.sha256 || "").slice(0, 12) || "NOT_PROVIDED")}</small>`
        : `<small>${escapeHtml(evidence.verification || "POLICY_REFERENCE")}</small>`;
      return `<tr><td><b>${escapeHtml(item.strategy_id)}</b></td><td>${escapeHtml(item.stage || "—")}</td><td><span class="verification-state ${statusClass}">${escapeHtml(status)}</span></td><td>${escapeHtml(signals)} / ${escapeHtml(decisions)}</td><td>${escapeHtml(routed)} / ${escapeHtml(fills)}</td><td>${escapeHtml(terminalText)}</td><td>${evidenceCell}</td></tr>`;
    });
    body.innerHTML = rows.join("");
  }

  function renderStage13PortfolioEvidence(data) {
    if (!data) return;
    const status = String(data.status || "NOT_RUN").toUpperCase();
    const badge = document.getElementById("ve-stage13-status");
    if (badge) {
      badge.textContent = status;
      const badgeClass = status.includes("RUNNING") ? "badge-virtual-only" : status === "FAILED" ? "badge-blocked" : "badge-neutral";
      badge.className = `status-badge ${badgeClass}`;
    }
    const money = (value) => {
      if (value == null || value === "") return "—";
      const amount = Number(value);
      return Number.isFinite(amount) ? `${amount.toLocaleString("ko-KR", { maximumFractionDigits: 2 })} KRW` : "—";
    };
    const config = data.configuration || {};
    const cap = Number(config.margin_cap);
    setText("ve-stage13-run-id", data.run_id || "NOT RUN");
    setText("ve-stage13-config", config.period_months
      ? `${config.period_months}M / ${money(config.initial_capital_krw)} / ${Number.isFinite(cap) ? `${(cap * 100).toFixed(0)}%` : "—"}`
      : "NOT RUN");

    const progress = data.progress || {};
    const batches = Number(progress.batches || 0);
    const totalBatches = Number(progress.total_batches || 0);
    const percent = Math.max(0, Math.min(100, Number(progress.percent || 0)));
    setText("ve-stage13-progress", `${batches.toLocaleString("ko-KR")} / ${totalBatches.toLocaleString("ko-KR")} (${percent.toFixed(1)}%)`);
    setText("ve-stage13-events", `${Number(progress.events || 0).toLocaleString("ko-KR")} / ${Number(progress.published_ticks || 0).toLocaleString("ko-KR")}`);
    setText("ve-stage13-peak-margin", money(progress.peak_margin_krw));
    const progressBar = document.getElementById("ve-stage13-progress-bar");
    if (progressBar) progressBar.value = percent;

    const body = document.getElementById("ve-stage13-strategy-rows");
    const strategies = Array.isArray(data.strategies) ? data.strategies : [];
    if (body) {
      body.innerHTML = strategies.map((item) => {
        const state = String(item.status || "WAITING");
        const stateClass = state === "SIGNAL_SEEN" ? "observed" : "neutral";
        const count = (value) => value == null ? "?" : Number(value).toLocaleString("ko-KR");
        return "<tr><td><b>" + escapeHtml(item.label || "") + "</b><small>" + escapeHtml(item.strategy_id || "") +
          "</small></td><td>" + count(item.signal_count) + "</td><td>" + count(item.non_execution_signal_count) +
          "</td><td>" + count(item.position_group_count) + "</td><td>" + count(item.order_legs) +
          "</td><td>" + count(item.filled_legs) + "</td><td>" + count(item.pending_legs) +
          "</td><td>" + escapeHtml(money(item.net_pnl_krw)) + "</td><td>" + escapeHtml(money(item.fees_krw)) +
          "</td><td><span class=\"verification-state " + stateClass + "\">" + escapeHtml(state) + "</span></td></tr>";
      }).join("") || '<tr><td colspan="10" class="text-muted">STAGE13_EVIDENCE_NOT_RUN</td></tr>';
    }

    const account = data.account || {};
    const interim = account.snapshot_status === "INTERIM_NOT_FINAL";
    const accountRows = [
      [interim ? "Interim cash delta (not final)" : "Cash delta", account.cash_delta_krw],
      [interim ? "Interim realized PnL" : "Realized PnL", account.realized_pnl_krw],
      [interim ? "Interim unrealized PnL" : "Unrealized PnL", account.unrealized_pnl_krw],
      [interim ? "Interim net PnL" : "Net PnL", account.account_net_pnl_krw],
      ["Fees", account.fee_total_krw],
    ];
    const accountTarget = document.getElementById("ve-stage13-account");
    if (accountTarget) {
      accountTarget.innerHTML = accountRows.map(([label, value]) => `<div class="verification-item"><span>${escapeHtml(label)}</span><b>${escapeHtml(money(value))}</b></div>`).join("");
    }

    const terminal = data.terminal || {};
    const terminalRows = [
      ["Open lots before liquidation", terminal.open_lots_before_liquidation],
      ["Open lots after liquidation", terminal.open_lots_after_liquidation],
      ["Pending legs", terminal.pending_legs],
      ["Cash reconciliation difference", terminal.cash_reconciliation_difference_krw],
      ["Liquidation groups", Array.isArray(terminal.liquidation_groups) ? terminal.liquidation_groups.length : null],
    ];
    const terminalTarget = document.getElementById("ve-stage13-terminal");
    if (terminalTarget) {
      if (terminal.status === "NOT_RUN_UNTIL_REPLAY_COMPLETES") {
        terminalTarget.textContent = "NOT RUN ? replay has not completed";
      } else {
        terminalTarget.innerHTML = terminalRows.map(([label, value]) =>
          "<div class=\"verification-item\"><span>" + escapeHtml(label) + "</span><b>" +
          escapeHtml(label === "Cash reconciliation difference" ? money(value) : (value == null ? "?" : Number(value).toLocaleString("ko-KR"))) +
          "</b></div>"
        ).join("");
      }
    }

    const checks = data.checks || {};
    const checksTarget = document.getElementById("ve-stage13-checks");
    if (checksTarget) {
      checksTarget.innerHTML = Object.entries(checks).map(([key, value]) => `<div class="verification-item"><span>${escapeHtml(key.replace(/_/g, " "))}</span><b>${value === true ? "PASS" : value === false ? "NOT PASS" : "NOT RUN"}</b></div>`).join("") || "NOT RUN";
    }

    const matrix = data.matrix || {};
    setText("ve-stage13-matrix-status", matrix.status || "NOT RUN");
    const matrixTarget = document.getElementById("ve-stage13-matrix");
    const matrixRuns = Array.isArray(matrix.runs) ? matrix.runs : [];
    if (matrixTarget) {
      matrixTarget.innerHTML = matrixRuns.length
        ? matrixRuns.map((item) => `<div class="verification-item"><span>${escapeHtml(item.run_id || item.id || "RUN")}</span><b>${escapeHtml(String(item.status || "UNKNOWN"))}</b></div>`).join("")
        : "NOT RUN";
    }

    const evidence = data.evidence || {};
    const evidenceText = evidence.progress_path
      ? "Progress: " + evidence.progress_path + " ? SHA256 " + String(evidence.progress_sha256 || "").slice(0, 16) + " ? S1 events " + Number(evidence.s1_event_count || 0).toLocaleString("ko-KR") + " ? S2 terminal quotes " + Number(evidence.s2_terminal_quote_rows || 0).toLocaleString("ko-KR") + " ? S4 terminal quotes " + Number(evidence.s4_terminal_quote_rows || 0).toLocaleString("ko-KR") + " ? Checkpoint " + (evidence.checkpoint_id || "NOT SAVED") + " ? Next batch " + (evidence.next_batch_index ?? "?")
      : "Evidence files and hashes will appear when the shared Runtime replay starts.";
    setText("ve-stage13-evidence", data.error ? `${evidenceText} · ERROR: ${data.error}` : evidenceText);
  }

  async function renderCurrentVerification() {
    const summary = document.getElementById("current-verification-summary");
    const grid = document.getElementById("current-verification-grid");
    if (!summary || !grid) return;
    try {
      const data = await apiFetch("/api/verification/current");
      const reports = Array.isArray(data.reports) ? data.reports : [];
      const byTrack = new Map(reports.map((item) => [item.strategy_id, item]));
      const target = Number(data.target_ticks || 5000);
      const passCount = reports.filter((item) => item.processed_ticks === target && !item.errors?.length).length;
      const blockedCount = reports.filter((item) => item.processed_ticks !== target || item.errors?.length).length;
      summary.innerHTML = [
        ["Basis", "CURRENT_BASELINE"], ["Target", target.toLocaleString("ko-KR") + " ticks / strategy"],
        ["Completed reports", reports.length + " / 9"], ["5,000-tick complete", passCount + " / 9"],
        ["Blocked / incomplete", blockedCount + " / 9"],
      ].map(([label, value]) => `<div><span>${escapeHtml(label)}</span><strong>${escapeHtml(value)}</strong></div>`).join("");
      const strategyRows = [
        ["TRACK 01", "TRACK1_TAIL_DEFENSE"], ["TRACK 02", "track2_asymmetric_trap"],
        ["TRACK 03", "Strategy_3_StatArb"], ["TRACK 04", "track4_gamma_scalping"],
        ["TRACK 05", "track5_gap_divergence"], ["TRACK 06", "track6_daily_tail_insurance"],
        ["TRACK 07", "track7_volatility_skew_weekly_insurance"],
        ["TRACK 08", "track8_macro_regime_monthly_strangle"],
        ["TRACK 09", "track9_event_overnight_insurance"],
      ];
      grid.innerHTML = strategyRows.map(([track, strategyId]) => {
        const item = byTrack.get(strategyId);
        if (!item) return `<div class="verification-item"><span>${track}</span><strong>${escapeHtml(strategyId)}</strong><span>Current baseline</span><b>NOT RUN</b></div>`;
        const result = item.result || {};
        const status = item.strategy_status?.[strategyId] || {};
        const complete = item.processed_ticks === target && !(item.errors || []).length;
        const state = complete ? "OBSERVED" : "BLOCKED / INCOMPLETE";
        return `<div class="verification-item"><span>${track}</span><strong>${escapeHtml(strategyId)}</strong><span>Ticks / source</span><b>${escapeHtml(String(item.processed_ticks) + " / " + target)} · ${escapeHtml(item.source || "?")}</b><span>Signal / Approved / Routed / Filled</span><b>${escapeHtml(String(status.reaction_signals ?? result.signals ?? 0) + " / " + String(status.approved ?? result.approved ?? 0) + " / " + String(status.routed ?? result.routed ?? 0) + " / " + String(status.filled_quantity ?? result.filled ?? 0))}</b><span>Verdict</span><b>${escapeHtml(state)}</b></div>`;
      }).join("");
    } catch (error) {
      summary.textContent = "CURRENT BASELINE VERIFICATION UNAVAILABLE: " + error.message;
      grid.innerHTML = "";
    }
  }

  function renderStrategyCompositionGraph(graph) {
    const legs = Array.isArray(graph?.legs) ? graph.legs.filter((leg) => leg && leg.trade_price != null) : [];
    if (!legs.length) {
      return '<div class="strategy-graph-unavailable">BUY / SELL DATA UNAVAILABLE</div>';
    }
    const plotted = legs.map((leg, index) => ({
      ...leg,
      xValue: Number.isFinite(Number(leg.strike)) ? Number(leg.strike) : index + 1,
      yValue: Number(leg.trade_price),
    })).filter((leg) => Number.isFinite(leg.yValue));
    if (!plotted.length) {
      return '<div class="strategy-graph-unavailable">TRADE VALUE UNAVAILABLE</div>';
    }
    const xs = plotted.map((leg) => leg.xValue);
    const ys = plotted.map((leg) => leg.yValue);
    const xmin = Math.min(...xs), xmax = Math.max(...xs);
    const ymin = Math.min(...ys), ymax = Math.max(...ys);
    const xspan = xmax === xmin ? 1 : xmax - xmin;
    const yspan = ymax === ymin ? Math.max(1, Math.abs(ymax) * 0.08) : ymax - ymin;
    const left = 28, right = 286, top = 12, bottom = 104;
    const x = (value) => left + ((value - xmin) / xspan) * (right - left);
    const y = (value) => bottom - ((value - ymin) / yspan) * (bottom - top);
    const bySide = (side) => plotted.filter((leg) => leg.side === side).sort((a,b) => a.xValue - b.xValue);
    const line = (items, cls) => items.length > 1
      ? `<polyline class="${cls}" points="${items.map((leg) => `${x(leg.xValue)},${y(leg.yValue)}`).join(" ")}"/>`
      : "";
    const points = plotted.map((leg) => {
      const cls = leg.side === "BUY" ? "strategy-graph-buy" : leg.side === "SELL" ? "strategy-graph-sell" : "strategy-graph-unknown";
      const label = `${leg.side} ${leg.option_type || leg.asset_type || ""} ${leg.strike ?? ""} @ ${leg.trade_price}`;
      return `<circle class="${cls}" cx="${x(leg.xValue)}" cy="${y(leg.yValue)}" r="4"><title>${escapeHtml(label)}</title></circle>`;
    }).join("");
    const buyCount = plotted.filter((leg) => leg.side === "BUY").length;
    const sellCount = plotted.filter((leg) => leg.side === "SELL").length;
    return `<div class="strategy-graph-wrap">
      <div class="strategy-graph-legend"><span class="legend-buy">BUY ${buyCount}</span><span class="legend-sell">SELL ${sellCount}</span><span>TRADE VALUE ONLY</span></div>
      <svg class="strategy-composition-svg" viewBox="0 0 300 120" role="img" aria-label="Strategy BUY SELL composition graph">
        <line class="strategy-graph-axis" x1="${left}" y1="${bottom}" x2="${right}" y2="${bottom}"/>
        <line class="strategy-graph-axis" x1="${left}" y1="${top}" x2="${left}" y2="${bottom}"/>
        ${line(bySide("BUY"), "strategy-graph-line-buy")}
        ${line(bySide("SELL"), "strategy-graph-line-sell")}
        ${points}
      </svg>
      <div class="strategy-graph-scale"><span>${escapeHtml(String(xmin))}</span><span>STRIKE / LEG</span><span>${escapeHtml(String(xmax))}</span></div>
    </div>`;
  }

  function renderStrategyControls(strategies) {
    const root = document.getElementById("op-strategy-controls");
    if (!root) return;
    root.innerHTML = strategies.map((item, index) => {
      const sid = escapeHtml(item.strategy_id);
      const version = escapeHtml(item.version);
      return `<div class="strategy-control-card">
        <div class="strategy-control-title"><span>STRATEGY ${String(index + 1).padStart(2, "0")}</span><strong>${sid}</strong></div>
        <span class="strategy-control-version">v${version}</span>
        <div class="strategy-readonly-state"><span>USE</span><b>${item.enabled ? "ON" : "OFF"}</b></div>
        <div class="strategy-readonly-state"><span>ENTRY</span><b>${item.entry_enabled ? "ON" : "OFF"}</b></div>
        <div class="strategy-readonly-state"><span>EXIT</span><b>${item.exit_enabled ? "ON" : "OFF"}</b></div>
      </div>`;
    }).join("");
  }

  function renderOptionProgram(data, controlModel = null) {
    setText("op-runtime-state", data.runtime_state || "STOPPED");
    setText("op-run-id", "RUN: " + (data.run_id || "?"));
    const market = data.market_input;
    setText("op-market-input", market ? (market.symbol || "?") + " @ " + numberText(market.last, 4) : "UNAVAILABLE");
    const result = data.last_result || {};
    setText("op-signals", result.signals ?? "?");
    setText("op-decisions", (result.approved ?? "?") + " / " + (result.rejected ?? "?"));
    setText("op-execution", (result.routed ?? "?") + " / " + (result.filled ?? "?"));
    const flow = data.flow || {};
    const flowItems = [["Market Input", flow.market_input],["Strategy", flow.strategy],["Signal", flow.signal],["Decision Approved", flow.decision_approved],["Risk / Router Rejected", flow.risk_or_router_rejected],["Order Routed", flow.order_routed],["Execution Filled", flow.execution_filled],["Position / PnL", flow.position_pnl]];
    const flowGrid = document.getElementById("op-flow-grid");
    if (flowGrid) flowGrid.innerHTML = flowItems.map(([label,value]) => `<div class="flow-node"><span>${escapeHtml(label)}</span><strong>${escapeHtml(value ?? "?")}</strong></div>`).join("");
    const strategies = Array.isArray(data.strategies) ? data.strategies : [];
    const controls = Array.isArray(controlModel?.strategies) ? controlModel.strategies : [];
    const controlById = new Map(controls.map((item) => [`${item.strategy_id}:${item.version}`, item]));
    const strategiesWithControls = strategies.map((item) => controlById.get(`${item.strategy_id}:${item.version}`) ? { ...item, ...controlById.get(`${item.strategy_id}:${item.version}`) } : item);
    renderStrategyControls(strategiesWithControls);
    const strategyGraphs = new Map((Array.isArray(data.strategy_graphs) ? data.strategy_graphs : []).map((item) => [item.strategy_id, item]));
    const grid = document.getElementById("op-strategy-grid");
    setText("op-strategy-count", strategies.length + " / 9");
    if (grid) grid.innerHTML = strategies.map(function(item,index) {
      const hasObservation = item.status !== null && item.status !== undefined;
      const status=item.status||{}; const state=item.enabled?"ENABLED":"DISABLED";
      const observation=item.observation_state||(hasObservation?"NO_SIGNAL_OBSERVED":"NOT RUN");
      const observedMetric=(value)=>hasObservation?(value??0):"NOT RUN";
      const cls=observation.includes("BLOCKED")||observation==="INPUT_UNAVAILABLE"?"blocked":(observation.includes("OBSERVED")?"observed":"neutral");
      const graph = strategyGraphs.get(item.strategy_id) || { data_status: "UNAVAILABLE", legs: [] };
      const pnl = graph.net_pnl;
      const pnlClass = pnl == null ? "pnl-neutral" : Number(pnl) >= 0 ? "pnl-positive" : "pnl-negative";
      const pnlLabel = pnl == null ? "STRATEGY INTEGRATED P/L UNAVAILABLE" : `STRATEGY INTEGRATED P/L ${moneyText(pnl)}`;
      const trades = Array.isArray(graph.trades) ? graph.trades : [];
      const closedRows = trades.filter((trade) => trade.complete === true);
      const closedPnls = closedRows.map((trade) => Number(trade.total_pnl)).filter(Number.isFinite).sort((a, b) => a - b);
      const pnlMedian = closedPnls.length ? (closedPnls.length % 2 ? closedPnls[(closedPnls.length - 1) / 2] : (closedPnls[closedPnls.length / 2 - 1] + closedPnls[closedPnls.length / 2]) / 2) : null;
      const pnlDistribution = closedPnls.length
        ? `closed rows ${closedPnls.length} · min ${moneyText(closedPnls[0])} · median ${moneyText(pnlMedian)} · max ${moneyText(closedPnls[closedPnls.length - 1])}`
        : "UNAVAILABLE — NO CLOSED TRADE RECORDS";
      const riskBudget = item.risk_budget_krw ?? status.risk_budget_krw ?? "NOT_PROVIDED";
      const riskState = item.risk_state ?? status.risk_state ?? "NOT_PROVIDED";
      const stopReason = item.stop_reason ?? status.stop_reason ?? status.stop_reason_code ?? "NOT_PROVIDED";
      const tradeLedger = trades.length ? `<div class="strategy-trade-ledger"><div class="strategy-trade-ledger-title">SYNTHETIC TRADE RECORDS · ENTRY → CLOSE / EXPIRY</div>${trades.map((trade, tradeIndex) => {
        const value = trade.total_pnl;
        const valueClass = value == null ? "pnl-neutral" : Number(value) >= 0 ? "pnl-positive" : "pnl-negative";
        const stateLabel = trade.complete ? "CLOSED" : "OPEN";
        return `<div class="strategy-trade-row"><span>#${tradeIndex + 1}</span><span>${escapeHtml(trade.expiry || "EXPIRY UNAVAILABLE")}</span><span>${escapeHtml(stateLabel)}</span><b class="${valueClass}">${escapeHtml(value == null ? "P/L UNAVAILABLE" : moneyText(value))}</b></div>`;
      }).join("")}</div>` : `<div class="strategy-trade-ledger-unavailable">TRADE-LEVEL P/L UNAVAILABLE</div>`;
      return `<article class="strategy-card"><div class="strategy-card-top"><span>TRACK ${String(index+1).padStart(2,"0")}</span><b>${escapeHtml(state)}</b></div><h4>${escapeHtml(item.strategy_id)}</h4><div class="strategy-version">${escapeHtml(item.version)}</div><div class="strategy-graph-heading"><span>OPTION / FUTURES COMPOSITION</span><b>BUY · SELL</b></div>${renderStrategyCompositionGraph(graph)}${tradeLedger}<div class="strategy-stats"><span>signals <b>${escapeHtml(observedMetric(status.reaction_signals))}</b></span><span>approved <b>${escapeHtml(observedMetric(status.approved))}</b></span><span>routed <b>${escapeHtml(observedMetric(status.routed))}</b></span><span>filled <b>${escapeHtml(observedMetric(status.filled_quantity))}</b></span></div><div class="strategy-evidence"><span>Source <b>${escapeHtml(item.source_status||"SOURCE_UNSPECIFIED")}</b></span><span>Runtime Input <b>${escapeHtml(item.runtime_input_status||"UNAVAILABLE")}</b></span><span>Signal <b>${escapeHtml(item.signal_status||observation)}</b></span><span>Risk Budget <b>${escapeHtml(riskBudget)}</b></span><span>Risk State <b>${escapeHtml(riskState)}</b></span><span>Stop Reason <b>${escapeHtml(stopReason)}</b></span></div><div class="strategy-pnl-footer ${pnlClass}">${escapeHtml(pnlLabel)}</div><div class="strategy-pnl-distribution">Synthetic P/L distribution: ${escapeHtml(pnlDistribution)}<br>30 completed round trips: NOT VERIFIED · PSB_UNVERIFIED</div><span class="verification-state ${cls}">${escapeHtml(observation)}</span></article>`;
    }).join("");
    const marketDetail=document.getElementById("op-market-detail"); if(marketDetail) marketDetail.textContent=JSON.stringify(market||{status:"UNAVAILABLE"},null,2);
    const accountDetail=document.getElementById("op-account-detail"); if(accountDetail) accountDetail.textContent=JSON.stringify({account:data.account,margin:data.margin,pnl:data.pnl,position:data.position,execution_reports:data.execution_reports},null,2);
    const verification=data.verification||{}; setText("op-e2e-status","FULL E2E: "+(verification.full_e2e_status||"NOT_CLAIMED"));
    const summary=document.getElementById("op-verification-summary"); if(summary) summary.innerHTML=[["Scope",verification.scope||"RUN_OBSERVATION_ONLY"],["Source",verification.source||"UNSPECIFIED"],["Environment",data.environment||"UNSPECIFIED"],["Scenario",data.scenario||"UNSPECIFIED"]].map(([label,value])=>`<div><span>${escapeHtml(label)}</span><strong>${escapeHtml(value)}</strong></div>`).join("");
    const vg=document.getElementById("op-verification-grid"); if(vg) vg.innerHTML=strategies.map(function(item,index){const st=item.status||{};return `<div class="verification-item"><span>TRACK ${String(index+1).padStart(2,"0")}</span><strong>${escapeHtml(item.strategy_id)}</strong><span>Current run observation</span><b>${escapeHtml(item.observation_state||(item.status?"NO_SIGNAL_OBSERVED":"NOT RUN"))}</b><span>Signals / Approved / Routed / Filled</span><b>${escapeHtml(item.status?(st.reaction_signals??0):"NOT RUN")} / ${escapeHtml(item.status?(st.approved??0):"NOT RUN")} / ${escapeHtml(item.status?(st.routed??0):"NOT RUN")} / ${escapeHtml(item.status?(st.filled_quantity??0):"NOT RUN")}</b></div>`;}).join("");
    const unavailable=data.unavailable_sections||[]; setText("op-unavailable",unavailable.length?unavailable.join(", "):"현재 Read Model에서 공급되지 않는 세부 항목 없음");
  }

  function renderHighSpeed(data) {
    const connected = data.connection_state === "CONNECTED";
    setText("hs-ticks", connected ? `${data.processed_ticks ?? 0} / ${data.total_ticks ?? 0}` : "?");
    setText("hs-decisions", connected ? (data.strategy_decisions_count ?? 0) : "?");
    setText("hs-orders", connected ? `${data.orders_submitted ?? 0} / ${data.orders_filled ?? 0}` : "?");
    setText("hs-pnl", moneyText(data.total_pnl));
    setText("hs-speed", `${numberText(data.speed_multiplier, 2)}x`);
    setText("hs-scenario", data.scenario_name || "?");
    const progress = Number(data.progress_ratio);
    const bar = document.getElementById("hs-progress");
    if (bar) { const percent = Number.isFinite(progress) ? Math.max(0, Math.min(100, progress * 100)) : 0; bar.value = percent; bar.textContent = `${percent}%`; }
    renderRows("hs-positions-tbody", data.positions, 5, (p) => `
      <tr><td class="mono">${escapeHtml(p.symbol)}</td><td>${escapeHtml(p.qty)}</td>
      <td class="mono">${numberText(p.avg_price)}</td><td class="mono">${numberText(p.current_price)}</td>
      <td class="mono">${escapeHtml(moneyText(p.pnl))}</td></tr>`);
  }

  async function refreshSyntheticPreview() {
    const scenario = document.getElementById("synthetic-scenario")?.value || "baseline";
    const seedInput = document.getElementById("synthetic-seed");
    const seed = seedInput?.value ?? "20261222";
    const status = document.getElementById("synthetic-preview-status");
    if (!/^\d+$/.test(String(seed))) { if (status) status.textContent = "Invalid seed"; return; }
    if (status) status.textContent = "Generating...";
    try {
      const data = await apiFetch(`/api/synthetic/preview?scenario=${encodeURIComponent(scenario)}&seed=${encodeURIComponent(seed)}`);
      const manifest = data.manifest || {};
      setText("synthetic-manifest", `ASSUMED_SYNTHETIC | ${manifest.scenario_name} | seed ${manifest.seed} | ${manifest.row_count} events | SHA-256 ${manifest.dataset_sha256 || "?"} | performance evidence: false | real-data evidence: false`);
      renderRows("synthetic-events", data.events, 5, (event) => `<tr><td>${escapeHtml(event.delivery_sequence)}</td><td class="mono">${escapeHtml(event.event_type)}</td><td>${escapeHtml(event.event_sequence)}</td><td>${escapeHtml(event.event_time_ms)}</td><td class="mono">${escapeHtml(JSON.stringify(event.payload))}</td></tr>`);
      if (status) status.textContent = `${data.events?.length || 0} events - in-memory only`;
      addAuditLog(`[SYNTHETIC] ${scenario} seed=${seed}: ${data.events?.length || 0} events previewed`);
    } catch (error) {
      if (status) status.textContent = `Preview failed: ${error.message}`;
      setText("synthetic-manifest", "No synthetic preview available.");
      addAuditLog(`[SYNTHETIC] preview failed: ${error.message}`, "error");
    }
  }

  async function runSyntheticS4Lifecycle() {
    const button = document.getElementById("synthetic-s4-run");
    const status = document.getElementById("synthetic-s4-status");
    const summary = document.getElementById("synthetic-s4-summary");
    if (button) button.disabled = true;
    if (status) status.textContent = "Running shared Runtime test...";
    if (summary) summary.textContent = "Executing the Stage 11 synthetic integration test. No real broker or Live endpoint is used.";
    try {
      const data = await apiFetch("/api/synthetic/run-s4-lifecycle", {
        method: "POST", headers: { "Content-Type": "application/json" }, body: "{}"
      });
      const p = data.properties || {};
      const steps = [
        { stage: "Natural option entry", result: "ATM CALL + PUT filled lots: " + (p.option_entry_filled_lots ?? "?") },
        { stage: "Natural delta hedge", result: "MINI futures hedge filled lots: " + (p.futures_hedge_entry_filled_lots ?? "?") },
        { stage: "Hedge unwind", result: "Residual futures lots: " + (p.futures_hedge_residual_lots_after_unwind ?? "?") },
        { stage: "15:10 terminal liquidation", result: "Remaining S4 lots: " + (p.terminal_s4_open_lots ?? "?") },
        { stage: "Runtime reconciliation", result: "Pending legs: " + (p.pending_legs ?? "?") },
        { stage: "Execution path", result: "Runtime execution commands: " + (p.execution_commands_issued ?? "?") }
      ];
      renderRows("synthetic-s4-steps", steps, 2, (step) => "<tr><td>" + escapeHtml(step.stage) + "</td><td>" + escapeHtml(step.result) + "</td></tr>");
      if (status) status.textContent = data.status + " | " + data.duration_seconds + "s";
      if (summary) summary.textContent = data.scope + " | " + data.runtime + " | scenario " + (p.scenario_id || "?") + " | entry " + (p.entry_time || "?") + " | terminal exit " + (p.terminal_exit_time || "?") + " | Live orders: " + data.live_orders;
      addAuditLog("[S4 SYNTHETIC] " + data.status + ": option entry, MINI hedge/unwind, terminal exit; residual lots=" + p.terminal_s4_open_lots + ", pending=" + p.pending_legs);
    } catch (error) {
      if (status) status.textContent = "FAIL: " + error.message;
      if (summary) summary.textContent = "Validation failed or timed out. No pass is claimed; inspect server/test output.";
      renderRows("synthetic-s4-steps", [], 2, () => "");
      addAuditLog("[S4 SYNTHETIC] lifecycle validation failed: " + error.message, "error");
    } finally {
      if (button) button.disabled = false;
    }
  }

  function renderVirtualExchange(data) {
    setText("vm-underlying", numberText(data.underlying_index_price));
    setText("vm-vkospi", data.volatility_index == null ? "?" : `${numberText(data.volatility_index)} %`);
    setText("vm-instruments", data.instruments_count ?? 0);
    setText("vm-feed-status", data.connection_state || "UNKNOWN");
    setText("vm-feed-badge", data.market_state || "UNKNOWN");
    setText("vm-latency", data.feed_latency_ms == null ? "LATENCY: ?" : `LATENCY: ${numberText(data.feed_latency_ms)} ms`);
    renderRows("vm-ticks-tbody", data.recent_ticks, 6, (t) => `
      <tr><td class="mono">${escapeHtml(t.code)}</td><td>${escapeHtml(t.name)}</td>
      <td class="mono">${numberText(t.price)}</td><td class="mono">${numberText(t.change)}</td>
      <td class="mono">${numberText(t.volume, 0)}</td><td class="mono text-muted">${escapeHtml(formatTime(t.time))}</td></tr>`);
    renderDepth(data.market_depth);
  }

  function renderDepth(depth) {
    const root = document.getElementById("vm-depth");
    if (!root) return;
    const asks = Array.isArray(depth?.asks) ? depth.asks : [];
    const bids = Array.isArray(depth?.bids) ? depth.bids : [];
    const rows = (items, cls) => items.map((x) => `<div class="depth-row"><span class="price ${cls}">${numberText(x.price)}</span><span class="qty">${escapeHtml(x.qty)}</span></div>`).join("");
    root.innerHTML = asks.length || bids.length ? `${rows(asks, "text-down")}<div class="depth-spread">${escapeHtml(depth.spread ?? "?")}</div>${rows(bids, "text-up")}` : `<div class="empty-state">No live market data</div>`;
  }

  function renderVirtualBroker(data) {
    setText("vb-cash", moneyText(data.cash_balance));
    setText("vb-margin", moneyText(data.margin_used));
    setText("vb-margin-available", moneyText(data.margin_available));
    setText("vb-realized", moneyText(data.realized_pnl));
    setText("vb-unrealized", moneyText(data.unrealized_pnl));
    setText("vb-account", data.account_number || "?");
    renderRows("vb-orders-tbody", data.active_orders, 6, (o) => `<tr><td class="mono">${escapeHtml(o.order_id)}</td><td class="mono">${escapeHtml(o.symbol)}</td><td>${escapeHtml(o.side)}</td><td>${escapeHtml(o.qty)}</td><td>${numberText(o.price)}</td><td>${escapeHtml(o.status)}</td></tr>`);
    renderRows("vb-positions-tbody", data.positions, 6, (p) => `<tr><td class="mono">${escapeHtml(p.symbol)}</td><td>${escapeHtml(p.name || p.symbol)}</td><td>${escapeHtml(p.qty)}</td><td class="mono">${numberText(p.avg_price)}</td><td class="mono">${numberText(p.current_price)}</td><td class="mono">${escapeHtml(moneyText(p.pnl))}</td></tr>`);
  }

  function renderPaper(data) {
    setText("paper-connection", data.connection_state || "UNKNOWN");
    setText("paper-auth", data.auth_state || "UNKNOWN");
    setText("paper-risk", data.risk_state || "UNKNOWN");
    setText("paper-account", data.account_number || "?");
    setText("paper-reason", data.blocked_reason || "?");
  }

  function renderLive(data) {
    setText("live-connection", data.connection_state || "UNKNOWN");
    setText("live-auth", data.auth_state || "UNKNOWN");
    setText("live-approval", data.live_approval ? "APPROVED" : "NOT APPROVED");
    setText("live-kill-switch", data.kill_switch_engaged ? "ENGAGED" : "NOT ENGAGED");
    setText("live-execution", data.execution_allowed ? "ALLOWED" : "BLOCKED");
    setText("live-reason", data.blocked_reason || "?");
  }

  function renderRows(id, rows, colspan, renderer) {
    const tbody = document.getElementById(id);
    if (!tbody) return;
    if (!Array.isArray(rows) || rows.length === 0) {
      tbody.innerHTML = `<tr><td colspan="${colspan}" class="empty-state">\ud45c\uc2dc\ud560 \ub370\uc774\ud130\uac00 \uc5c6\uc2b5\ub2c8\ub2e4</td></tr>`;
      return;
    }
    tbody.innerHTML = rows.map(renderer).join("");
  }

  function formatTime(value) {
    if (!value) return "?";
    const text = String(value);
    return text.length >= 19 ? text.slice(11, 19) : text;
  }

  function addAuditLog(message, level = "info") {
    if (!auditLogBox || !message) return;
    const signature = `${level}:${message}`;
    if (auditLogBox.dataset.last === signature) return;
    auditLogBox.dataset.last = signature;
    const line = document.createElement("div");
    line.className = `log-line log-${level}`;
    line.textContent = `[${new Date().toLocaleTimeString("ko-KR")}] ${message}`;
    auditLogBox.appendChild(line);
  }

  async function poll() {
    if (pollInFlight || document.visibilityState !== "visible") return;
    pollInFlight = true;
    try {
      await fetchSummary();
      await fetchTabDetail(currentTab);
    } finally {
      pollInFlight = false;
    }
  }

  let savedOrder = null;
  try { savedOrder = JSON.parse(localStorage.getItem("p200:tabOrder") || "null"); } catch (_) { savedOrder = null; }
  if (Array.isArray(savedOrder)) {
    const nav = document.querySelector(".tabs-nav");
    const buttons = new Map([...tabButtons].map((btn) => [btn.dataset.tab, btn]));
    savedOrder.forEach((tabId) => { const btn = buttons.get(tabId); if (btn) nav?.appendChild(btn); });
  }
  document.getElementById("synthetic-refresh")?.addEventListener("click", refreshSyntheticPreview);
  document.getElementById("synthetic-s4-run")?.addEventListener("click", runSyntheticS4Lifecycle);
  document.getElementById("synthetic-scenario")?.addEventListener("change", refreshSyntheticPreview);
  document.getElementById("synthetic-seed")?.addEventListener("change", refreshSyntheticPreview);
  refreshSyntheticPreview();
  switchTab(currentTab);
  fetchSummary();
  fetchTabDetail(currentTab);
  refreshRunControls();
  setInterval(poll, pollIntervalMs);
});
