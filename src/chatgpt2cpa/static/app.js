const el = {
  form: document.getElementById("convertForm"),
  rawJson: document.getElementById("rawJson"),
  fileName: document.getElementById("fileName"),
  clearBtn: document.getElementById("clearBtn"),
  generateCpaBtn: document.getElementById("generateCpaBtn"),
  generateSub2apiBtn: document.getElementById("generateSub2apiBtn"),
  errorBox: document.getElementById("errorBox"),
  emptyResult: document.getElementById("emptyResult"),
  resultBox: document.getElementById("resultBox"),
  summary: document.getElementById("summary"),
  warnings: document.getElementById("warnings"),
  statusPill: document.getElementById("statusPill"),
  downloadBtn: document.getElementById("downloadBtn"),
  copyNameBtn: document.getElementById("copyNameBtn"),
};

let generated = null;

function setError(message) {
  el.errorBox.textContent = message || "";
  el.errorBox.classList.toggle("hidden", !message);
}

function setResultActionState(enabled) {
  el.downloadBtn.disabled = !enabled;
  el.downloadBtn.setAttribute("aria-disabled", enabled ? "false" : "true");
  el.copyNameBtn.disabled = !enabled;
  el.copyNameBtn.setAttribute("aria-disabled", enabled ? "false" : "true");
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

function renderWarnings(warnings) {
  el.warnings.replaceChildren();
  warnings.forEach((warning) => {
    const item = document.createElement("div");
    item.className = "warning";
    item.textContent = warning;
    el.warnings.append(item);
  });
}

function renderCpaResult(filename, downloadData, warnings) {
  el.summary.replaceChildren(
    kv("文件名", filename),
    kv("导出格式", "CPA"),
    kv("邮箱", downloadData.email),
    kv("账号 ID", downloadData.account_id),
    kv("套餐", downloadData.plan_type),
    kv("过期时间", downloadData.expired),
    kv("access_token", downloadData.access_token ? "已包含" : "缺失"),
    kv("session_token", downloadData.session_token ? "已包含" : "缺失"),
    kv("refresh_token", downloadData.refresh_token ? "已包含" : "缺失"),
    kv("id_token", downloadData.id_token_synthetic ? "占位 claims" : downloadData.id_token ? "真实 token" : "缺失"),
  );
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
  renderWarnings(warnings);
}

function renderResult(exportFormat, filename, downloadData, warnings) {
  el.emptyResult.classList.add("hidden");
  el.resultBox.classList.remove("hidden");
  if (exportFormat === "sub2api") {
    renderSub2apiResult(filename, downloadData, warnings);
  } else {
    renderCpaResult(filename, downloadData, warnings);
  }
  const label = exportFormat === "sub2api" ? "sub2api" : "CPA";
  el.statusPill.textContent = warnings.length ? `${label} 已生成` : `${label} 可用`;
  el.statusPill.className = `pill ${warnings.length ? "warn" : "ok"}`;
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
  const body = `${JSON.stringify(generated.download_data, null, 2)}\n`;
  triggerDownload(generated.filename, body);
}

async function requestExport(exportFormat) {
  generated = null;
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

  generated = body;
  renderResult(body.export_format, body.filename, body.download_data, body.warnings);
  downloadGenerated();
}

el.form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const exportFormat = event.submitter?.dataset.exportFormat || "cpa";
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

el.downloadBtn.addEventListener("click", () => {
  downloadGenerated();
});

el.copyNameBtn.addEventListener("click", async () => {
  if (!generated) {
    setError("请先生成结果。");
    setResultActionState(false);
    return;
  }
  try {
    await navigator.clipboard.writeText(generated.filename);
    el.copyNameBtn.textContent = "已复制";
    window.setTimeout(() => {
      el.copyNameBtn.textContent = "复制文件名";
    }, 1200);
  } catch {
    setError("复制失败。");
  }
});

el.clearBtn.addEventListener("click", () => {
  el.rawJson.value = "";
  el.fileName.value = "";
  generated = null;
  setError("");
  setResultActionState(false);
  el.statusPill.textContent = "未生成";
  el.statusPill.className = "pill";
  el.emptyResult.classList.remove("hidden");
  el.resultBox.classList.add("hidden");
});

setResultActionState(false);
