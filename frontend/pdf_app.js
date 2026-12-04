(() => {
  "use strict";

  const $ = (selector) => document.querySelector(selector);
  const apiBaseInput = $("#apiBase");
  const notice = $("#notice");
  const apiStatus = $("#apiStatus");
  const connectionLabel = $("#connectionLabel");

  // Must match the endpoints exposed by api_link.py.
  const routes = {
    child: () => `/reports/child/${encodeURIComponent(value("childId"))}`,
    mother: () => `/reports/mother/${encodeURIComponent(value("motherId"))}`,
    household: () => `/reports/household/${encodeURIComponent(value("householdId"))}`,
    visit: () => `/reports/visit/${encodeURIComponent(value("visitId"))}`,
    "full-children": () => "/reports/full-table/children",
    "full-home_records": () => "/reports/full-table/home_records",
    "full-pregnancies": () => "/reports/full-table/pregnancies",
    "full-visits": () => "/reports/full-table/visits",
    "child-vaccination": () => "/reports/children/vaccination",
    "mother-vaccination": () => "/reports/mothers/vaccination",
    "pregnancy-status": () => `/reports/pregnancies/status?status=${encodeURIComponent(value("pregnancyStatus") || "ALL")}`,
    "visit-flag": () => `/reports/visits/flag?flag=${encodeURIComponent(value("visitFlag") || "ALL")}`
  };

  function value(id) {
    return document.getElementById(id)?.value.trim() || "";
  }

  function apiBase() {
    return apiBaseInput.value.trim().replace(/\/+$/, "");
  }

  function showNotice(message, isError = false) {
    notice.textContent = message;
    notice.className = `notice show${isError ? " error" : ""}`;
    window.clearTimeout(showNotice.timer);
    showNotice.timer = window.setTimeout(() => notice.classList.remove("show"), 7000);
  }

  function requiredValue(id, label) {
    const input = document.getElementById(id);
    if (!input || !input.value.trim()) {
      input?.focus();
      showNotice(`Please enter ${label}.`, true);
      return false;
    }
    return true;
  }

  function getFilename(contentDisposition, fallback) {
    if (!contentDisposition) return fallback;
    const utf = contentDisposition.match(/filename\\*=UTF-8''([^;]+)/i);
    if (utf) return decodeURIComponent(utf[1].replace(/["']/g, ""));
    const normal = contentDisposition.match(/filename="?([^";]+)"?/i);
    return normal ? normal[1] : fallback;
  }

  async function readError(response) {
    const contentType = response.headers.get("content-type") || "";
    if (contentType.includes("application/json")) {
      const data = await response.json();
      return data.detail || data.message || `HTTP ${response.status}`;
    }
    const text = await response.text();
    return text.slice(0, 500) || `HTTP ${response.status}`;
  }

  async function downloadReport(key, button) {
    const required = {
      child: ["childId", "child beneficiary ID"],
      mother: ["motherId", "mother beneficiary ID"],
      household: ["householdId", "household beneficiary ID"],
      visit: ["visitId", "visit ID"]
    }[key];

    if (required && !requiredValue(required[0], required[1])) return;

    const route = routes[key];
    if (!route) {
      showNotice("This report has no configured API route.", true);
      return;
    }

    if (!apiBase()) {
      showNotice("Enter the FastAPI address first.", true);
      apiBaseInput.focus();
      return;
    }

    const originalText = button.textContent;
    button.disabled = true;
    button.textContent = "Generating PDF…";

    try {
      const response = await fetch(`${apiBase()}${route()}`, {
        method: "GET",
        headers: { Accept: "application/pdf, application/json" }
      });

      if (!response.ok) {
        throw new Error(await readError(response));
      }

      const blob = await response.blob();
      if (!blob.size) throw new Error("The API returned an empty file.");

      // The bridge should return application/pdf. This catches JSON/HTML error pages.
      const firstBytes = new Uint8Array(await blob.slice(0, 5).arrayBuffer());
      const signature = String.fromCharCode(...firstBytes);
      if (signature !== "%PDF-") {
        throw new Error("The response is not a valid PDF. Check the FastAPI route and server console.");
      }

      const fallback = `asha_sakhi_${key.replace(/[^a-z0-9]+/gi, "_")}.pdf`;
      const filename = getFilename(response.headers.get("content-disposition"), fallback);
      const objectUrl = URL.createObjectURL(blob);
      const anchor = document.createElement("a");
      anchor.href = objectUrl;
      anchor.download = filename;
      document.body.appendChild(anchor);
      anchor.click();
      anchor.remove();
      window.setTimeout(() => URL.revokeObjectURL(objectUrl), 1500);
      showNotice(`${filename} downloaded.`);
    } catch (error) {
      console.error("Report generation error:", error);
      showNotice(`Could not generate PDF: ${error.message}`, true);
    } finally {
      button.disabled = false;
      button.textContent = originalText;
    }
  }

  async function checkApi() {
    if (!apiBase()) {
      showNotice("Enter the FastAPI base URL first.", true);
      return;
    }

    apiStatus.textContent = "Checking backend…";
    apiStatus.style.color = "";
    try {
      const response = await fetch(`${apiBase()}/health`);
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const result = await response.json();

      if (!result.database_exists) {
        throw new Error(`API is running, but database was not found: ${result.database_path}`);
      }

      apiStatus.textContent = `Connected · Database found`;
      apiStatus.style.color = "#237b55";
      connectionLabel.textContent = "API and database connected";
      const dot = document.querySelector(".status-dot");
      if (dot) dot.style.background = "#67d39c";
      showNotice("Backend and database connection successful.");
    } catch (error) {
      apiStatus.textContent = `Connection issue: ${error.message}`;
      apiStatus.style.color = "#a13c36";
      connectionLabel.textContent = "API connection issue";
      const dot = document.querySelector(".status-dot");
      if (dot) dot.style.background = "#e7bd63";
      showNotice(`Backend check failed: ${error.message}. Confirm Uvicorn is running and the API URL is correct.`, true);
    }
  }

  document.querySelectorAll("[data-report]").forEach((button) => {
    button.addEventListener("click", () => downloadReport(button.dataset.report, button));
  });

  $("#checkApiBtn")?.addEventListener("click", checkApi);

  document.querySelectorAll(".nav-link").forEach((link) => {
    link.addEventListener("click", () => {
      document.querySelectorAll(".nav-link").forEach((item) => item.classList.remove("active"));
      link.classList.add("active");
    });
  });
})();
