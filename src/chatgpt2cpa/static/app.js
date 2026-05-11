const el = {
  form: document.getElementById("convertForm"),
  rawJson: document.getElementById("rawJson"),
  fileInput: document.getElementById("fileInput"),
  pickFilesBtn: document.getElementById("pickFilesBtn"),
  loadExampleBtn: document.getElementById("loadExampleBtn"),
  fileName: document.getElementById("fileName"),
  clearBtn: document.getElementById("clearBtn"),
  formatTabs: Array.from(document.querySelectorAll("[data-export-format]")),
  generateCpaBtn: document.getElementById("generateCpaBtn"),
  generateSub2apiBtn: document.getElementById("generateSub2apiBtn"),
  generateCockpitBtn: document.getElementById("generateCockpitBtn"),
  errorBox: document.getElementById("errorBox"),
  emptyResult: document.getElementById("emptyResult"),
  resultBox: document.getElementById("resultBox"),
  summary: document.getElementById("summary"),
  warnings: document.getElementById("warnings"),
  accountTableBody: document.getElementById("accountTableBody"),
  statCount: document.getElementById("statCount"),
  statFormat: document.getElementById("statFormat"),
  statSkipped: document.getElementById("statSkipped"),
  outputPreview: document.getElementById("outputPreview"),
  statusPill: document.getElementById("statusPill"),
  downloadBtn: document.getElementById("downloadBtn"),
  copyOutputBtn: document.getElementById("copyOutputBtn"),
};

const exampleSession = {
  access_token: "placeholder-access-token",
  refresh_token: "placeholder-refresh-token",
  session_token: "placeholder-session-token",
  user: {
    email: "demo@example.com",
  },
  account: {
    id: "acc_placeholder",
    plan_type: "plus",
  },
};

let generated = null;
let selectedExportFormat = "sub2api";

function setError(message) {
  el.errorBox.textContent = message || "";
  el.errorBox.classList.toggle("hidden", !message);
}

function setResultActionState(enabled) {
  el.downloadBtn.disabled = !enabled;
  el.downloadBtn.setAttribute("aria-disabled", enabled ? "false" : "true");
  el.copyOutputBtn.disabled = !enabled;
  el.copyOutputBtn.setAttribute("aria-disabled", enabled ? "false" : "true");
}

function setSelectedFormat(exportFormat) {
  selectedExportFormat = exportFormat;
  el.formatTabs.forEach((button) => {
    button.setAttribute("aria-pressed", button.dataset.exportFormat === exportFormat ? "true" : "false");
  });
}

function asArray(value) {
  if (Array.isArray(value)) {
    return value;
  }
  if (value) {
    return [value];
  }
  return [];
}

function kv(label, value) {
  const row = document.createElement("div");
  row.className = "kv";
  const key = document.createElement("div");
  key.className = "k";
  key.textContent = label;
  const val = document.createElement("div");
  val.className = "v";
  val.textContent = value || "-";
  row.append(key, val);
  return row;
}

function tokenStatus(data) {
  return [
    data.access_token ? "access" : "access 缺失",
    data.refresh_token ? "refresh" : "refresh 缺失",
    data.session_token ? "session" : "session 缺失",
    data.id_token_synthetic ? "id 占位" : data.id_token ? "id" : "id 缺失",
  ].join(" / ");
}

function credentialsForAccount(item) {
  return item.credentials || item;
}

function renderWarnings(warnings) {
  el.warnings.replaceChildren();
  warnings.forEach((warning) => {
    const item = document.createElement("div");
    item.className = "warning";
    item.textContent = warning;
    el.warnings.append(item);
  });
}

function renderAccountRows(accounts) {
  el.accountTableBody.replaceChildren();
  accounts.forEach((item) => {
    const credentials = credentialsForAccount(item);
    const row = document.createElement("tr");
    const email = document.createElement("td");
    const accountId = document.createElement("td");
    const planType = document.createElement("td");
    const tokens = document.createElement("td");
    email.textContent = credentials.email || item.name || "-";
    accountId.textContent = credentials.account_id || credentials.chatgpt_account_id || "-";
    planType.textContent = credentials.plan_type || credentials.chatgpt_plan_type || "-";
    tokens.textContent = tokenStatus(credentials);
    row.append(email, accountId, planType, tokens);
    el.accountTableBody.append(row);
  });
}

function renderCpaResult(filename, downloadData, warnings) {
  const accounts = asArray(downloadData);
  const first = accounts[0] || {};
  el.summary.replaceChildren(
    kv("文件名", filename),
    kv("导出格式", "CPA"),
    kv("邮箱", first.email),
    kv("账号 ID", first.account_id),
    kv("套餐", first.plan_type),
    kv("过期时间", first.expired),
    kv("access_token", first.access_token ? "已包含" : "缺失"),
    kv("session_token", first.session_token ? "已包含" : "缺失"),
    kv("refresh_token", first.refresh_token ? "已包含" : "缺失"),
    kv("id_token", first.id_token_synthetic ? "占位 claims" : first.id_token ? "真实 token" : "缺失"),
  );
  renderAccountRows(accounts);
  renderWarnings(warnings);
}

function renderSub2apiResult(filename, downloadData, warnings) {
  const accounts = Array.isArray(downloadData.accounts) ? downloadData.accounts : [];
  const first = accounts[0] || {};
  const credentials = first.credentials || {};

  el.summary.replaceChildren(
    kv("文件名", filename),
    kv("导出格式", "sub2api"),
    kv("账号数量", String(accounts.length)),
    kv("首个账号名", first.name || "-"),
    kv("credentials.type", credentials.type || "-"),
    kv("邮箱", credentials.email || "-"),
    kv("账号 ID", credentials.account_id || credentials.chatgpt_account_id || "-"),
    kv("套餐", credentials.plan_type || credentials.chatgpt_plan_type || "-"),
    kv("过期时间", credentials.expired || "-"),
    kv("access_token", credentials.access_token ? "已包含" : "缺失"),
    kv("refresh_token", credentials.refresh_token ? "已包含" : "缺失"),
    kv("id_token", credentials.id_token_synthetic ? "占位 claims" : credentials.id_token ? "真实 token" : "缺失"),
  );
  renderAccountRows(accounts);
  renderWarnings(warnings);
}

function renderCockpitResult(filename, downloadData, warnings) {
  const accounts = asArray(downloadData);
  const first = accounts[0] || {};
  el.summary.replaceChildren(
    kv("文件名", filename),
    kv("导出格式", "Cockpit"),
    kv("邮箱", first.email),
    kv("账号 ID", first.account_id),
    kv("过期时间", first.expired),
    kv("access_token", first.access_token ? "已包含" : "缺失"),
    kv("refresh_token", first.refresh_token ? "已包含" : "缺失"),
    kv("id_token", first.id_token ? "已包含" : "缺失"),
  );
  renderAccountRows(accounts);
  renderWarnings(warnings);
}

function formatLabel(exportFormat) {
  if (exportFormat === "sub2api") {
    return "sub2api";
  }
  if (exportFormat === "cockpit") {
    return "Cockpit";
  }
  return "CPA";
}

function renderResult(exportFormat, filename, downloadData, warnings, accountCount, skipped) {
  const skippedItems = skipped || [];
  const label = formatLabel(exportFormat);
  el.emptyResult.classList.add("hidden");
  el.resultBox.classList.remove("hidden");
  el.statCount.textContent = String(accountCount || 0);
  el.statFormat.textContent = label;
  el.statSkipped.textContent = String(skippedItems.length);
  if (exportFormat === "sub2api") {
    renderSub2apiResult(filename, downloadData, warnings);
  } else if (exportFormat === "cockpit") {
    renderCockpitResult(filename, downloadData, warnings);
  } else {
    renderCpaResult(filename, downloadData, warnings);
  }
  if (generated) {
    el.outputPreview.value = generated.outputText;
  }
  el.statusPill.textContent = warnings.length || skippedItems.length ? `${label} 已生成` : `${label} 可用`;
  el.statusPill.className = `pill ${warnings.length || skippedItems.length ? "warn" : "ok"}`;
  setResultActionState(true);
}

function triggerDownload(filename, body) {
  const blob = new Blob([body], { type: "application/json;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  document.body.append(link);
  link.click();
  link.remove();
  window.setTimeout(() => {
    URL.revokeObjectURL(url);
  }, 1000);
}

function downloadGenerated() {
  if (!generated) {
    setError("请先生成结果。");
    setResultActionState(false);
    return;
  }
  triggerDownload(generated.filename, generated.outputText);
}

async function copyText(text) {
  if (navigator.clipboard?.writeText) {
    try {
      await navigator.clipboard.writeText(text);
      return;
    } catch {
    }
  }

  const textarea = document.createElement("textarea");
  textarea.value = text;
  textarea.readOnly = true;
  textarea.style.position = "fixed";
  textarea.style.left = "-9999px";
  textarea.style.top = "0";
  document.body.append(textarea);
  let copied = false;
  try {
    textarea.select();
    textarea.setSelectionRange(0, textarea.value.length);
    copied = document.execCommand("copy");
  } finally {
    textarea.remove();
  }
  if (!copied) {
    throw new Error("copy failed");
  }
}

async function requestExport(exportFormat) {
  generated = null;
  setSelectedFormat(exportFormat);
  setError("");
  setResultActionState(false);

  const response = await fetch("/api/convert", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      raw_json: el.rawJson.value.trim(),
      filename: el.fileName.value.trim(),
      export_format: exportFormat,
    }),
  });

  const body = await response.json();
  if (!response.ok) {
    throw new Error(body.detail || "转换失败");
  }

  generated = { ...body, outputText: `${JSON.stringify(body.download_data, null, 2)}\n` };
  renderResult(
    body.export_format,
    body.filename,
    body.download_data,
    body.warnings || [],
    body.account_count,
    body.skipped || [],
  );
  downloadGenerated();
}

async function readFiles(files) {
  const selectedFiles = Array.from(files || []);
  if (!selectedFiles.length) {
    return;
  }
  try {
    const parsed = [];
    for (const file of selectedFiles) {
      const text = await file.text();
      parsed.push(JSON.parse(text));
    }
    el.rawJson.value = JSON.stringify(selectedFiles.length === 1 ? parsed[0] : parsed, null, 2);
    setError("");
  } catch (error) {
    setError(error instanceof Error ? `读取 JSON 文件失败：${error.message}` : "读取 JSON 文件失败。");
  } finally {
    el.fileInput.value = "";
  }
}

el.form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const exportFormat = event.submitter?.dataset.exportFormat || selectedExportFormat || "sub2api";
  try {
    await requestExport(exportFormat);
  } catch (error) {
    el.statusPill.textContent = "失败";
    el.statusPill.className = "pill bad";
    el.emptyResult.classList.remove("hidden");
    el.resultBox.classList.add("hidden");
    setResultActionState(false);
    setError(error instanceof Error ? error.message : "转换失败");
  }
});

el.formatTabs.forEach((button) => {
  button.addEventListener("click", () => {
    setSelectedFormat(button.dataset.exportFormat);
  });
});

el.pickFilesBtn.addEventListener("click", () => {
  el.fileInput.click();
});

el.fileInput.addEventListener("change", () => {
  readFiles(el.fileInput.files);
});

el.loadExampleBtn.addEventListener("click", () => {
  el.rawJson.value = JSON.stringify(exampleSession, null, 2);
  setError("");
});

el.downloadBtn.addEventListener("click", () => {
  downloadGenerated();
});

el.copyOutputBtn.addEventListener("click", async () => {
  if (!generated) {
    setError("请先生成结果。");
    setResultActionState(false);
    return;
  }
  try {
    await copyText(generated.outputText);
    el.copyOutputBtn.textContent = "已复制";
    window.setTimeout(() => {
      el.copyOutputBtn.textContent = "复制输出";
    }, 1200);
  } catch {
    setError("复制失败。");
  }
});

el.clearBtn.addEventListener("click", () => {
  el.rawJson.value = "";
  el.fileName.value = "";
  el.outputPreview.value = "";
  el.accountTableBody.replaceChildren();
  el.statCount.textContent = "0";
  el.statFormat.textContent = "-";
  el.statSkipped.textContent = "0";
  generated = null;
  setError("");
  setResultActionState(false);
  el.statusPill.textContent = "未生成";
  el.statusPill.className = "pill";
  el.emptyResult.classList.remove("hidden");
  el.resultBox.classList.add("hidden");
  setSelectedFormat("sub2api");
});

setSelectedFormat(selectedExportFormat);
setResultActionState(false);
