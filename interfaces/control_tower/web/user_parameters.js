(() => {
  "use strict";

  const $ = (id) => document.getElementById(id);
  const dialog = $("user-parameters-dialog");
  if (!dialog) return;

  let model = null;
  let validationRegistry = null;
  let editMode = false;
  let changes = {};
  let validationResult = null;
  let validationSequence = 0;

  const escapeHtml = (value) => String(value ?? "").replace(/[&<>"']/g, (char) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[char]);

  const displayValue = (value) => value === null ? "null" : (typeof value === "object" ? JSON.stringify(value) : String(value));

  async function requestJson(url, options = {}) {
    const response = await fetch(url, {
      cache: "no-store",
      headers: { "Content-Type": "application/json", ...(options.headers || {}) },
      ...options
    });
    const payload = await response.json();
    if (!response.ok || payload.success === false) {
      const error = payload.error || {};
      throw new Error(error.message || error.code || "REQUEST_FAILED");
    }
    return payload;
  }

  function setFeedback(message, kind = "") {
    const el = $("up-feedback");
    el.textContent = message;
    el.className = "up-feedback" + (kind ? " is-" + kind : "");
  }

  function statusPill(label, kind = "") {
    return '<span class="up-status-pill ' + escapeHtml(kind) + '">' + escapeHtml(label) + "</span>";
  }

  function renderStatus() {
    const validation = model.validation || {};
    $("up-validation-status").textContent = validation.valid ? (validation.warnings?.length ? "WARN" : "PASS") : "BLOCK";
    $("up-capital-status").textContent = model.capital_state?.capital_krw === null ? "null" : displayValue(model.capital_state?.capital_krw);
    $("up-entry-status").textContent = "New entries: 0 (validation-only)";
    $("up-monotonicity").textContent = model.risk_monotonicity?.status || "UNKNOWN";
    const last = model.last_commit_impact || {};
    $("up-head-status").textContent = last.status === "NO_PARAMETER_VALUE_CHANGES" ? "No value changes" : (last.status || "Unavailable");
    $("up-head-hash").textContent = last.head ? "HEAD " + last.head : "";
    const connectivity = validationRegistry?.parameter_connectivity || {};
    const decisionStatus = validationRegistry?.global_facts?.a22 || validationRegistry?.global_facts?.a21_u5 || {};
    const decisionTotal = decisionStatus.decision_cards_total ?? decisionStatus.unique_decision_cards ?? "?";
    const decisionApplied = decisionStatus.decision_cards_applied ?? decisionStatus.applied_decisions ?? 0;
    const decisionPending = decisionStatus.decision_cards_pending ?? decisionStatus.pending_decisions ?? Math.max(0, Number(decisionTotal === "?" ? 0 : decisionTotal) - decisionApplied - (decisionStatus.open_mismatches ?? 0));
    $("up-connectivity-status").textContent = validationRegistry
      ? `CONNECTED ${connectivity.CONNECTED ?? "?"} / FILE_ONLY ${connectivity.FILE_ONLY ?? "?"} / LOCAL_ONLY ${connectivity.sync_groups?.local_only ?? "?"} sync groups | Cards ${decisionTotal}: ${decisionApplied} applied / ${decisionPending} pending / ${decisionBlocked} blocked / ${decisionStatus.open_mismatches ?? 0} unresolved mismatches | ${validationRegistry.parameter_revalidation_status || "CURRENT"}`
      : "Parameter-to-validation mapping: NOT_PROVIDED";
    if (!validation.valid) setFeedback(validation.errors.join(" | "), "error");
    else if (validation.warnings?.length) setFeedback(validation.warnings.join(" | "), "error");
    else setFeedback("Loaded " + model.parameter_count + " parameters. Editable: " + model.editable_count + "; read-only: " + model.blocked_count + ".", "success");
  }

  function renderFilters() {
    const select = $("up-strategy-filter");
    const selected = select.value;
    const groups = [...new Set(model.parameters.map((item) => item.strategy || "Common"))].sort();
    select.innerHTML = '<option value="">All groups</option>' + groups.map((group) =>
      '<option value="' + escapeHtml(group) + '">' + escapeHtml(group) + "</option>"
    ).join("");
    if (groups.includes(selected)) select.value = selected;
  }

  function inputFor(item, value) {
    const type = String(item.type || "string").toLowerCase();
    const val = value === null ? "" : displayValue(value);
    if (Array.isArray(item.enum) && item.enum.length) {
      return '<select class="up-value-input" data-param-path="' + escapeHtml(item.path) + '" data-type="' + escapeHtml(type) + '"' + (editMode ? "" : " disabled") + '>' +
        item.enum.map((option) => '<option value="' + escapeHtml(option) + '"' + (String(option) === val ? " selected" : "") + ">" + escapeHtml(option) + "</option>").join("") +
        "</select>";
    }
    if (type.includes("boolean")) {
      return '<select class="up-value-input" data-param-path="' + escapeHtml(item.path) + '" data-type="' + escapeHtml(type) + '"' + (editMode ? "" : " disabled") + '>' +
        '<option value="true"' + (val === "true" ? " selected" : "") + '>true</option>' +
        '<option value="false"' + (val === "false" ? " selected" : "") + '>false</option></select>';
    }
    const numeric = type.includes("integer") || type.includes("number") || type === "int" || type === "float";
    const min = item.minimum === null || item.minimum === undefined ? "" : ' min="' + escapeHtml(item.minimum) + '"';
    const max = item.maximum === null || item.maximum === undefined ? "" : ' max="' + escapeHtml(item.maximum) + '"';
    const step = type.includes("integer") || type === "int" ? ' step="1"' : ' step="any"';
    return '<input class="up-value-input" data-param-path="' + escapeHtml(item.path) + '" data-type="' + escapeHtml(type) + '" type="' + (numeric ? "number" : "text") + '" value="' + escapeHtml(val) + '"' + min + max + (numeric ? step : "") + (editMode ? "" : " disabled") + '>';
  }

  function renderParameters() {
    const search = $("up-search").value.trim().toLowerCase();
    const selected = $("up-strategy-filter").value;
    const rows = model.parameters.filter((item) => {
      if (selected && item.strategy !== selected) return false;
      const haystack = [item.path, item.meaning, item.source, item.unit, item.read_only_reason].join(" ").toLowerCase();
      return !search || haystack.includes(search);
    }).sort((a, b) => String(a.strategy).localeCompare(String(b.strategy)) || a.path.localeCompare(b.path));

    let html = "";
    let lastGroup = null;
    const connectedParameterIds = new Set(validationRegistry?.parameter_connectivity?.connected_parameter_ids || []);
    const sensitivityMappings = validationRegistry?.parameter_connectivity?.sensitivity_test_mappings || [];
    for (const item of rows) {
      const group = item.strategy || "Common";
      if (group !== lastGroup) {
        lastGroup = group;
        html += '<tr class="up-group-row"><td colspan="6">' + escapeHtml(group) + "</td></tr>";
      }
      const value = Object.prototype.hasOwnProperty.call(changes, item.path) ? changes[item.path] : item.value;
      const range = [item.minimum, item.maximum].map((v) => v === null || v === undefined ? "—" : displayValue(v)).join(" .. ");
      const impacts = [
        item.meaning ? "<strong>" + escapeHtml(item.meaning) + "</strong>" : "",
        item.impact_up ? "<div>Up: " + escapeHtml(item.impact_up) + "</div>" : "",
        item.impact_down ? "<div>Down: " + escapeHtml(item.impact_down) + "</div>" : ""
      ].filter(Boolean).join("");
      const connectivityState = connectedParameterIds.has(item.path) ? "CONNECTED" : (item.sync_mode === "local_only" ? "LOCAL_ONLY" : "FILE_ONLY");
      const sensitivity = sensitivityMappings.find((mapping) => mapping.parameter === item.path);
      const sensitivityLabel = sensitivity ? (sensitivity.test + " ? " + sensitivity.expected_direction) : "No passing sensitivity test mapped";
      const connection = Array.isArray(item.connection) ? item.connection.map((v) => {
        if (typeof v === "string") return v;
        return v.path ? (v.path + (v.key ? ":" + v.key : "")) : JSON.stringify(v);
      }).join("\n") : displayValue(item.connection);
      let state = statusPill(connectivityState);
      if (!item.editable) state += statusPill(item.read_only_reason === "OPERATIONAL_CAPITAL_OR_RISK_READ_ONLY" ? "RISK READ ONLY" :
        item.read_only_reason === "SAFETY_SWITCH_FORBIDDEN" ? "FORBIDDEN" : "SYNC BLOCKED", "block");
      else if (item.sync_mode === "mapped") state += statusPill("MAPPED", "pass");
      html += '<tr data-param-row="' + escapeHtml(item.path) + '">' +
        '<td><div class="up-parameter-path">' + escapeHtml(item.path) + '</div></td>' +
        '<td>' + (item.editable ? inputFor(item, value) : '<span class="up-readonly">' + escapeHtml(displayValue(value)) + "</span>") + '</td>' +
        '<td>' + escapeHtml(item.unit || "—") + '<div class="up-meta">' + escapeHtml(range) + '</div></td>' +
        '<td><div class="up-meta">' + impacts + '</div></td>' +
        '<td><div class="up-meta">' + escapeHtml(item.source || "—") + '</div><div class="up-meta">' + escapeHtml(connection || "—") + '</div></td>' +
        '<td>' + state + '<div class="up-meta">' + escapeHtml(item.validation_status || "") + '</div><div class="up-meta">Sensitivity: ' + escapeHtml(sensitivityLabel) + '</div><div class="up-meta">' + escapeHtml(item.read_only_reason || "") + '</div></td>' +
        "</tr>";
    }
    $("up-parameters-body").innerHTML = html || '<tr><td colspan="6">No matching parameters.</td></tr>';
    $("up-parameters-body").querySelectorAll("[data-param-path]").forEach((input) => {
      input.addEventListener("change", onParameterChange);
    });
  }

  function renderCReference() {
    const rows = model.c_reference || [];
    $("up-c-reference-body").innerHTML = rows.map((row) =>
      "<tr><td>" + escapeHtml(row.id) + "</td><td>" + escapeHtml(displayValue(row.value)) +
      "</td><td>" + escapeHtml(row.unit || "—") + "</td><td>" + escapeHtml(row.source || "—") + "</td></tr>"
    ).join("");
  }

  function renderLastCommit() {
    const last = model.last_commit_impact || {};
    const rows = last.changes || [];
    const body = rows.length ? '<div class="up-table-scroll"><table class="up-table"><thead><tr><th>Parameter</th><th>HEAD value</th><th>Working value</th><th>Revalidation</th></tr></thead><tbody>' +
      rows.map((row) => "<tr><td>" + escapeHtml(row.path) + "</td><td>" + escapeHtml(displayValue(row.before)) +
        "</td><td>" + escapeHtml(displayValue(row.after)) + "</td><td>" + escapeHtml(row.revalidation_scope) + "</td></tr>").join("") +
      "</tbody></table></div>" :
      '<p class="up-meta">No parameter value changes versus HEAD. Comments/metadata changes are not counted as value changes.</p>';
    $("up-last-commit-table-wrap").innerHTML = body;
  }

  function parseInput(input) {
    const type = String(input.dataset.type || "string").toLowerCase();
    const raw = input.value;
    if (raw === "" && type.includes("nullable")) return null;
    if (type.includes("boolean")) return raw === "true";
    if (type.includes("integer") || type === "int") {
      if (raw === "") throw new Error("Integer value is required.");
      return Number.parseInt(raw, 10);
    }
    if (type.includes("number") || type === "float") {
      if (raw === "") throw new Error("Numeric value is required.");
      return Number(raw);
    }
    return raw;
  }

  function collectChanges() {
    const next = {};
    $("up-parameters-body").querySelectorAll("[data-param-path]").forEach((input) => {
      const path = input.dataset.paramPath;
      const item = model.parameters.find((entry) => entry.path === path);
      if (!item) return;
      try {
        const value = parseInput(input);
        if (JSON.stringify(value) !== JSON.stringify(item.value)) next[path] = value;
      } catch (error) {
        next[path] = "__INVALID__";
      }
    });
    changes = next;
    return next;
  }

  function renderValidation(result) {
    validationResult = result;
    const panel = $("up-impact-panel");
    panel.hidden = false;
    const errors = result.errors || [];
    const warnings = result.warnings || [];
    const impactRows = result.changed || [];
    const affected = new Set();
    impactRows.forEach((row) => {
      const candidate = row.strategy || String(row.path || "").split(".")[0];
      if (/^S[1-9]$/.test(candidate)) affected.add(candidate);
      else if (String(row.path || "").startsWith("GLOBAL.")) {
        Object.keys(validationRegistry?.strategies || {}).forEach((sid) => affected.add(sid));
      }
    });
    const tests = [...affected].sort().flatMap((sid) =>
      (validationRegistry?.strategies?.[sid]?.evidence || [])
        .filter((entry) => entry.kind === "test")
        .map((entry) => `${sid}: ${entry.path}`)
    );
    const reverifyBanner = impactRows.length
      ? '<p class="up-reverify-required"><strong>RE-VERIFY_REQUIRED</strong> — this change invalidates the affected synthetic Stage 2–4 evidence until the listed tests are rerun.</p>' +
        '<p class="up-meta">Affected strategies: ' + escapeHtml([...affected].sort().join(", ") || "UNVERIFIED") + '</p>' +
        '<p class="up-meta">Tests to rerun: ' + escapeHtml(tests.join(" · ") || "NOT_PROVIDED") + '</p>'
      : "";
    $("up-validation-errors").innerHTML = [
      reverifyBanner,
      ...errors.map((x) => '<p class="text-danger">BLOCK: ' + escapeHtml(x) + "</p>"),
      ...warnings.map((x) => '<p class="text-warning">WARN: ' + escapeHtml(x) + "</p>")
    ].join("") || '<p class="up-meta">Validation passed. No warnings.</p>';
    $("up-impact-table-wrap").innerHTML = impactRows.length ?
      '<h4>Parameter impact</h4><div class="up-table-scroll"><table class="up-table"><thead><tr><th>Parameter</th><th>Before</th><th>After</th><th>Up impact</th><th>Down impact</th><th>Revalidation</th></tr></thead><tbody>' +
      impactRows.map((row) => "<tr><td>" + escapeHtml(row.path) + "</td><td>" + escapeHtml(displayValue(row.before)) +
        "</td><td>" + escapeHtml(displayValue(row.after)) + "</td><td>" + escapeHtml(row.impact_up || "—") +
        "</td><td>" + escapeHtml(row.impact_down || "—") + "</td><td>" + escapeHtml(row.revalidation_scope || "—") + "</td></tr>").join("") +
      "</tbody></table></div>" : '<p class="up-meta">No changed parameter values.</p>';

    const syncRows = result.sync_preview?.rows || [];
    $("up-sync-preview").innerHTML = '<h4>sync --dry-run preview (no apply)</h4>' + (syncRows.length ?
      '<div class="up-table-scroll"><table class="up-table"><thead><tr><th>Parameter</th><th>Target</th><th>Before</th><th>After</th><th>Status</th></tr></thead><tbody>' +
      syncRows.map((row) => "<tr><td>" + escapeHtml(row.parameter) + "</td><td>" +
        escapeHtml((row.target || "") + (row.target_key ? ":" + row.target_key : "")) + "</td><td>" +
        escapeHtml(displayValue(row.before)) + "</td><td>" + escapeHtml(displayValue(row.after)) +
        "</td><td>" + escapeHtml(row.status) + "</td></tr>").join("") +
      "</tbody></table></div>" : '<p class="up-meta">No target changes.</p>');
    $("up-save").disabled = !result.valid || !impactRows.length;
    $("up-save-status").textContent = result.valid ? (impactRows.length ? "Validated. Confirm to write USER_PARAMETERS.yaml only." : "No pending changes.") : "Validation blocked. Fix errors before saving.";
    if (result.valid) setFeedback(warnings.length ? warnings.join(" | ") : "Draft validation passed. Sync preview only; no sync was applied.", warnings.length ? "error" : "success");
    else setFeedback("Draft validation blocked. No file has been written.", "error");
  }

  async function validateDraft() {
    const currentSequence = ++validationSequence;
    const draft = collectChanges();
    if (!Object.keys(draft).length) {
      validationResult = null;
      $("up-impact-panel").hidden = true;
      $("up-save").disabled = true;
      $("up-save-status").textContent = "No pending changes.";
      setFeedback("No pending parameter changes.");
      return;
    }
    if (Object.values(draft).includes("__INVALID__")) {
      $("up-impact-panel").hidden = false;
      $("up-validation-errors").textContent = "BLOCK: One or more inputs have invalid values.";
      $("up-save").disabled = true;
      $("up-save-status").textContent = "Invalid input.";
      return;
    }
    try {
      const payload = await requestJson("/api/user-parameters/validate", {
        method: "POST",
        body: JSON.stringify({ changes: draft })
      });
      if (currentSequence !== validationSequence) return;
      renderValidation(payload.result);
    } catch (error) {
      if (currentSequence !== validationSequence) return;
      setFeedback(error.message, "error");
      $("up-save").disabled = true;
    }
  }

  function onParameterChange() {
    validateDraft();
  }

  function renderAll() {
    if (!model) return;
    renderStatus();
    renderFilters();
    renderParameters();
    renderCReference();
    renderLastCommit();
    $("up-edit-mode").textContent = editMode ? "Disable editing" : "Enable editing";
    $("up-save").disabled = true;
  }

  async function loadModel() {
    setFeedback("Loading USER_PARAMETERS.yaml and schema...");
    try {
      const loaded = await Promise.all([
        requestJson("/api/user-parameters"),
        requestJson("/api/validation/evidence").catch(() => null)
      ]);
      model = loaded[0];
      validationRegistry = loaded[1];
      changes = {};
      validationResult = null;
      renderAll();
      $("up-impact-panel").hidden = true;
    } catch (error) {
      setFeedback(error.message, "error");
    }
  }

  async function saveDraft() {
    if (!model) return;
    const draft = collectChanges();
    if (!Object.keys(draft).length || Object.values(draft).includes("__INVALID__")) return;
    if (!validationResult || !validationResult.valid) {
      await validateDraft();
      if (!validationResult || !validationResult.valid) return;
    }
    const confirmed = window.confirm("Write the validated values to config/USER_PARAMETERS.yaml only? No sync apply, manifest update, commit or push will run.");
    if (!confirmed) return;
    try {
      const response = await requestJson("/api/user-parameters/save", {
        method: "POST",
        body: JSON.stringify({ changes: draft, expected_sha256: model.sha256 })
      });
      setFeedback("Saved USER_PARAMETERS.yaml only. Sync and Git actions were not performed.", "success");
      editMode = false;
      await loadModel();
      $("up-save-status").textContent = "Saved. SHA-256: " + response.result.sha256;
    } catch (error) {
      setFeedback(error.message, "error");
    }
  }

  $("btn-user-parameters")?.addEventListener("click", async () => {
    if (!dialog.open) dialog.showModal();
    await loadModel();
  });
  $("up-close").addEventListener("click", () => dialog.close());
  $("up-refresh").addEventListener("click", async () => {
    if (Object.keys(changes).length && !window.confirm("Discard pending edits and reload the file?")) return;
    await loadModel();
  });
  $("up-edit-mode").addEventListener("click", () => {
    editMode = !editMode;
    renderParameters();
    $("up-edit-mode").textContent = editMode ? "Disable editing" : "Enable editing";
  });
  $("up-search").addEventListener("input", renderParameters);
  $("up-strategy-filter").addEventListener("change", renderParameters);
  $("up-discard").addEventListener("click", () => {
    changes = {};
    validationResult = null;
    renderParameters();
    $("up-impact-panel").hidden = true;
    $("up-save").disabled = true;
    $("up-save-status").textContent = "Pending changes discarded.";
    setFeedback("Pending changes discarded.");
  });
  $("up-save").addEventListener("click", saveDraft);
})();
