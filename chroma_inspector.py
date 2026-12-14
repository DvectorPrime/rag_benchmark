"""Lightweight local web UI to inspect documents and chunks stored in ChromaDB."""

import argparse
import json
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

import chromadb


PROJECT_ROOT = Path(__file__).resolve().parent
COLLECTION_NAME = "velostack_docs"


def default_chroma_dir() -> Path:
    """Return the latest populated ragv*/chroma_db directory, falling back to ragv1/chroma_db."""
    candidates = sorted(
        (path for path in PROJECT_ROOT.glob("ragv*/chroma_db") if path.is_dir()),
        reverse=True,
    )
    for candidate in candidates:
        if any(candidate.iterdir()):
            return candidate
    return PROJECT_ROOT / "ragv1" / "chroma_db"


CHROMA_DIR = default_chroma_dir()


HTML_PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>ChromaDB Document Inspector</title>
  <style>
    :root {
      --bg: #0f172a;
      --panel: #1e293b;
      --panel-2: #162033;
      --border: #334155;
      --text: #e2e8f0;
      --muted: #94a3b8;
      --accent: #38bdf8;
      --accent-soft: rgba(56, 189, 248, 0.14);
      --ok: #34d399;
      --warn: #fbbf24;
      --danger: #f87171;
      --mono: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      --sans: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: var(--sans);
      background: var(--bg);
      color: var(--text);
      height: 100vh;
      display: flex;
      flex-direction: column;
      overflow: hidden;
    }
    header {
      padding: 14px 20px;
      border-bottom: 1px solid var(--border);
      background: var(--panel-2);
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 14px;
      justify-content: space-between;
    }
    .title-group h1 {
      margin: 0;
      font-size: 16px;
      font-weight: 600;
      letter-spacing: 0.2px;
    }
    .title-group .subtitle {
      font-size: 12px;
      color: var(--muted);
      font-family: var(--mono);
      margin-top: 2px;
    }
    .header-controls {
      display: flex;
      gap: 12px;
      flex: 1;
      justify-content: flex-end;
      flex-wrap: wrap;
    }
    .search-form {
      display: flex;
      gap: 6px;
      flex: 1;
      min-width: 260px;
      max-width: 440px;
    }
    .search-form input {
      flex: 1;
      padding: 8px 12px;
      border-radius: 8px;
      border: 1px solid var(--border);
      background: var(--bg);
      color: var(--text);
      font-family: var(--mono);
      font-size: 13px;
      outline: none;
    }
    .search-form input:focus {
      border-color: var(--accent);
      box-shadow: 0 0 0 2px var(--accent-soft);
    }
    button.keyword-btn {
      background: var(--warn);
      color: #1e1b06;
    }
    button {
      padding: 9px 14px;
      border-radius: 8px;
      border: 1px solid var(--border);
      background: var(--accent);
      color: #082f49;
      font-weight: 600;
      font-size: 13px;
      cursor: pointer;
    }
    button:hover { filter: brightness(1.06); }
    button.secondary {
      background: var(--panel);
      color: var(--text);
      font-weight: 500;
      padding: 6px 10px;
      font-size: 12px;
    }
    .layout {
      display: flex;
      flex: 1;
      min-height: 0;
    }
    aside {
      width: 310px;
      min-width: 240px;
      border-right: 1px solid var(--border);
      background: var(--panel-2);
      display: flex;
      flex-direction: column;
      min-height: 0;
    }
    .sidebar-header {
      padding: 12px;
      border-bottom: 1px solid var(--border);
    }
    .sidebar-header input {
      width: 100%;
      padding: 7px 10px;
      border-radius: 6px;
      border: 1px solid var(--border);
      background: var(--bg);
      color: var(--text);
      font-size: 12px;
      font-family: var(--mono);
      outline: none;
    }
    .sidebar-header input:focus { border-color: var(--accent); }
    .sidebar-count {
      margin-top: 6px;
      font-size: 11px;
      color: var(--muted);
    }
    .doc-list {
      flex: 1;
      overflow-y: auto;
      padding: 6px;
    }
    .doc-item {
      padding: 8px 10px;
      border-radius: 6px;
      cursor: pointer;
      margin-bottom: 4px;
      border: 1px solid transparent;
    }
    .doc-item:hover { background: var(--panel); }
    .doc-item.active {
      background: var(--accent-soft);
      border-color: var(--accent);
    }
    .doc-item-id {
      font-family: var(--mono);
      font-size: 12px;
      font-weight: 600;
      word-break: break-all;
    }
    .doc-item-meta {
      margin-top: 3px;
      font-size: 11px;
      color: var(--muted);
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
    }
    main {
      flex: 1;
      overflow-y: auto;
      padding: 20px 24px;
      min-width: 0;
    }
    .empty-state {
      max-width: 520px;
      margin: 60px auto;
      text-align: center;
      color: var(--muted);
      line-height: 1.6;
    }
    .doc-header {
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 16px 18px;
      margin-bottom: 16px;
    }
    .doc-header-top {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
    }
    .doc-header h2 {
      margin: 0;
      font-family: var(--mono);
      font-size: 17px;
      color: var(--accent);
      word-break: break-all;
    }
    .stats-row {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin-top: 10px;
    }
    .badge {
      font-size: 11px;
      font-family: var(--mono);
      padding: 3px 8px;
      border-radius: 999px;
      background: var(--bg);
      border: 1px solid var(--border);
      color: var(--text);
    }
    .badge.status-active { border-color: var(--ok); color: var(--ok); }
    .badge.status-deprecated, .badge.status-archived {
      border-color: var(--warn);
      color: var(--warn);
    }
    .chunk-toolbar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      margin-bottom: 12px;
      flex-wrap: wrap;
    }
    .keyword-bar {
      display: flex;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
    }
    .keyword-bar input[type="text"] {
      padding: 7px 10px;
      border-radius: 6px;
      border: 1px solid var(--border);
      background: var(--panel);
      color: var(--text);
      font-family: var(--mono);
      font-size: 12px;
      width: 260px;
      outline: none;
    }
    .keyword-bar input[type="text"]:focus {
      border-color: var(--warn);
    }
    .match-counter {
      font-size: 12px;
      font-family: var(--mono);
      color: var(--warn);
      min-width: 84px;
    }
    .filter-toggle {
      display: inline-flex;
      align-items: center;
      gap: 5px;
      font-size: 12px;
      color: var(--muted);
      cursor: pointer;
      user-select: none;
    }
    .chunk-card.has-match {
      border-color: rgba(251, 191, 36, 0.55);
    }
    .match-pill {
      font-size: 11px;
      font-family: var(--mono);
      padding: 2px 7px;
      border-radius: 999px;
      background: rgba(251, 191, 36, 0.18);
      border: 1px solid rgba(251, 191, 36, 0.55);
      color: #fde68a;
      margin-left: 8px;
    }
    .chunk-card {
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 10px;
      margin-bottom: 14px;
      overflow: hidden;
    }
    .chunk-card.highlighted {
      border-color: var(--accent);
      box-shadow: 0 0 0 1px var(--accent);
    }
    .chunk-card-header {
      padding: 10px 14px;
      background: var(--panel-2);
      border-bottom: 1px solid var(--border);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      flex-wrap: wrap;
    }
    .chunk-id {
      font-family: var(--mono);
      font-size: 13px;
      font-weight: 600;
    }
    .chunk-meta-inline {
      font-size: 11px;
      color: var(--muted);
      font-family: var(--mono);
    }
    .chunk-body {
      padding: 14px;
      white-space: pre-wrap;
      word-break: break-word;
      font-family: var(--mono);
      font-size: 13px;
      line-height: 1.6;
      background: var(--bg);
    }
    details.meta-details {
      border-top: 1px solid var(--border);
      padding: 8px 14px;
      font-size: 12px;
      background: var(--panel);
    }
    details.meta-details summary {
      cursor: pointer;
      color: var(--muted);
      user-select: none;
    }
    details.meta-details pre {
      margin: 8px 0 0;
      font-family: var(--mono);
      font-size: 12px;
      white-space: pre-wrap;
      color: #cbd5e1;
    }
    mark {
      background: #facc15;
      color: #0f172a;
      font-weight: 700;
      padding: 1px 3px;
      border-radius: 3px;
    }
    mark.active-mark {
      background: #fb923c;
      color: #0f172a;
      outline: 2px solid #fff;
    }
    .error-banner {
      padding: 14px 16px;
      border-radius: 8px;
      border: 1px solid var(--danger);
      background: rgba(248, 113, 113, 0.12);
      color: #fecaca;
      font-size: 13px;
    }
  </style>
</head>
<body>
  <header>
    <div class="title-group">
      <h1>ChromaDB Document Inspector</h1>
      <div class="subtitle" id="collectionInfo">Loading collection...</div>
    </div>
    <div class="header-controls">
      <form class="search-form" id="lookupForm">
        <input
          id="docInput"
          type="text"
          list="docSuggestions"
          placeholder="doc_id or chunk id (e.g. err-api-gateway-2026)..."
          autocomplete="off"
        />
        <datalist id="docSuggestions"></datalist>
        <button type="submit">Inspect Doc</button>
      </form>
      <form class="search-form" id="keywordSearchForm">
        <input
          id="globalKeywordInput"
          type="text"
          placeholder="Search keyword across all chunks..."
          autocomplete="off"
        />
        <button type="submit" class="keyword-btn">Find Keyword</button>
      </form>
    </div>
  </header>

  <div class="layout">
    <aside>
      <div class="sidebar-header">
        <input id="sidebarFilter" type="text" placeholder="Filter doc_ids..." />
        <div class="sidebar-count" id="sidebarCount">0 documents</div>
      </div>
      <div class="doc-list" id="docList"></div>
    </aside>

    <main id="mainContent">
      <div class="empty-state">
        Enter a <code>doc_id</code> (or a specific chunk ID like
        <code>err-api-gateway-2026-0000</code>) above, or click any document on the left
        to inspect all chunks and metadata saved in ChromaDB.
      </div>
    </main>
  </div>

  <script>
    let allDocs = [];
    let currentData = null;
    let activeDocId = null;
    let activeMarks = [];
    let activeMarkIndex = -1;

    const docInput = document.getElementById("docInput");
    const globalKeywordInput = document.getElementById("globalKeywordInput");
    const docSuggestions = document.getElementById("docSuggestions");
    const sidebarFilter = document.getElementById("sidebarFilter");
    const sidebarCount = document.getElementById("sidebarCount");
    const docList = document.getElementById("docList");
    const mainContent = document.getElementById("mainContent");
    const collectionInfo = document.getElementById("collectionInfo");

    async function loadDocsList() {
      const res = await fetch("/api/docs");
      const data = await res.json();
      allDocs = data.docs || [];
      collectionInfo.textContent =
        `${data.collection} · ${data.doc_count} docs · ${data.total_chunks} chunks`;

      docSuggestions.innerHTML = "";
      for (const doc of allDocs) {
        const option = document.createElement("option");
        option.value = doc.doc_id;
        docSuggestions.appendChild(option);
      }
      renderSidebar();

      const params = new URLSearchParams(window.location.search);
      const initialId = params.get("id");
      const initialQ = params.get("q") || "";
      if (initialId) {
        docInput.value = initialId;
        lookup(initialId, initialQ);
      } else if (initialQ) {
        globalKeywordInput.value = initialQ;
        searchKeywordEverywhere(initialQ);
      }
    }

    function renderSidebar() {
      const filter = sidebarFilter.value.trim().toLowerCase();
      const filtered = filter
        ? allDocs.filter((d) =>
            d.doc_id.toLowerCase().includes(filter) ||
            (d.source || "").toLowerCase().includes(filter)
          )
        : allDocs;

      sidebarCount.textContent = `${filtered.length} of ${allDocs.length} documents`;
      docList.innerHTML = "";

      for (const doc of filtered) {
        const item = document.createElement("div");
        item.className = "doc-item" + (doc.doc_id === activeDocId ? " active" : "");

        const idEl = document.createElement("div");
        idEl.className = "doc-item-id";
        idEl.textContent = doc.doc_id;
        item.appendChild(idEl);

        const metaEl = document.createElement("div");
        metaEl.className = "doc-item-meta";
        const parts = [`${doc.chunk_count} chunk${doc.chunk_count === 1 ? "" : "s"}`];
        if (doc.status) parts.push(doc.status);
        if (doc.environment) parts.push(doc.environment);
        metaEl.textContent = parts.join(" · ");
        item.appendChild(metaEl);

        item.addEventListener("click", () => {
          docInput.value = doc.doc_id;
          lookup(doc.doc_id, globalKeywordInput.value.trim());
        });
        docList.appendChild(item);
      }
    }

    async function lookup(rawId, initialHighlight = "") {
      const id = rawId.trim();
      if (!id) return;

      const url = new URL(window.location.href);
      url.searchParams.set("id", id);
      if (initialHighlight) {
        url.searchParams.set("q", initialHighlight);
      } else {
        url.searchParams.delete("q");
      }
      window.history.replaceState({}, "", url);

      mainContent.innerHTML = '<div class="empty-state">Loading chunks...</div>';
      const res = await fetch(`/api/lookup?id=${encodeURIComponent(id)}`);
      const data = await res.json();

      if (!res.ok) {
        currentData = null;
        activeDocId = null;
        renderSidebar();
        mainContent.innerHTML = "";
        const err = document.createElement("div");
        err.className = "error-banner";
        err.textContent = data.error || "Lookup failed.";
        mainContent.appendChild(err);
        return;
      }

      currentData = data;
      activeDocId = data.doc_id || null;
      renderSidebar();
      renderResult(data, initialHighlight);
    }

    async function searchKeywordEverywhere(rawKeyword) {
      const keyword = rawKeyword.trim();
      if (!keyword) return;

      const url = new URL(window.location.href);
      url.searchParams.delete("id");
      url.searchParams.set("q", keyword);
      window.history.replaceState({}, "", url);

      activeDocId = null;
      renderSidebar();
      mainContent.innerHTML = '<div class="empty-state">Searching all chunks...</div>';

      const res = await fetch(`/api/search?q=${encodeURIComponent(keyword)}`);
      const data = await res.json();

      if (!res.ok) {
        mainContent.innerHTML = "";
        const err = document.createElement("div");
        err.className = "error-banner";
        err.textContent = data.error || "Keyword search failed.";
        mainContent.appendChild(err);
        return;
      }

      renderGlobalSearchResults(data);
    }

    function countOccurrences(text, keyword) {
      if (!keyword) return 0;
      const lowerText = text.toLowerCase();
      const lowerKey = keyword.toLowerCase();
      let count = 0;
      let idx = lowerText.indexOf(lowerKey, 0);
      while (idx !== -1) {
        count += 1;
        idx = lowerText.indexOf(lowerKey, idx + lowerKey.length);
      }
      return count;
    }

    function appendHighlightedText(container, text, keyword) {
      if (!keyword) {
        container.textContent = text;
        return;
      }
      const lowerText = text.toLowerCase();
      const lowerKey = keyword.toLowerCase();
      let cursor = 0;
      let idx = lowerText.indexOf(lowerKey, cursor);
      while (idx !== -1) {
        if (idx > cursor) {
          container.appendChild(document.createTextNode(text.slice(cursor, idx)));
        }
        const mark = document.createElement("mark");
        mark.textContent = text.slice(idx, idx + keyword.length);
        container.appendChild(mark);
        cursor = idx + keyword.length;
        idx = lowerText.indexOf(lowerKey, cursor);
      }
      if (cursor < text.length) {
        container.appendChild(document.createTextNode(text.slice(cursor)));
      }
    }

    function focusMark(index, counterEl) {
      if (!activeMarks.length) {
        if (counterEl) counterEl.textContent = "";
        return;
      }
      for (const m of activeMarks) m.classList.remove("active-mark");
      activeMarkIndex = ((index % activeMarks.length) + activeMarks.length) % activeMarks.length;
      const target = activeMarks[activeMarkIndex];
      target.classList.add("active-mark");
      target.scrollIntoView({ behavior: "smooth", block: "center" });
      if (counterEl) {
        counterEl.textContent = `${activeMarkIndex + 1} / ${activeMarks.length} matches`;
      }
    }

    function renderGlobalSearchResults(data) {
      mainContent.innerHTML = "";
      const chunks = data.chunks || [];

      const header = document.createElement("div");
      header.className = "doc-header";
      const h2 = document.createElement("h2");
      h2.textContent = `Keyword results for "${data.keyword}"`;
      header.appendChild(h2);

      const statsRow = document.createElement("div");
      statsRow.className = "stats-row";
      const addBadge = (text) => {
        const b = document.createElement("span");
        b.className = "badge";
        b.textContent = text;
        statsRow.appendChild(b);
      };
      addBadge(`${data.total_matches} match${data.total_matches === 1 ? "" : "es"}`);
      addBadge(`${chunks.length} matching chunk${chunks.length === 1 ? "" : "s"}`);
      addBadge(`${data.doc_count} document${data.doc_count === 1 ? "" : "s"}`);
      header.appendChild(statsRow);
      mainContent.appendChild(header);

      if (!chunks.length) {
        const empty = document.createElement("div");
        empty.className = "empty-state";
        empty.textContent = `No chunks in ChromaDB contain "${data.keyword}".`;
        mainContent.appendChild(empty);
        return;
      }

      const toolbar = document.createElement("div");
      toolbar.className = "chunk-toolbar";
      const navBar = document.createElement("div");
      navBar.className = "keyword-bar";
      const counterEl = document.createElement("span");
      counterEl.className = "match-counter";
      const prevBtn = document.createElement("button");
      prevBtn.className = "secondary";
      prevBtn.textContent = "↑ Prev match";
      prevBtn.addEventListener("click", () => focusMark(activeMarkIndex - 1, counterEl));
      const nextBtn = document.createElement("button");
      nextBtn.className = "secondary";
      nextBtn.textContent = "↓ Next match";
      nextBtn.addEventListener("click", () => focusMark(activeMarkIndex + 1, counterEl));
      navBar.appendChild(prevBtn);
      navBar.appendChild(nextBtn);
      navBar.appendChild(counterEl);
      toolbar.appendChild(navBar);
      mainContent.appendChild(toolbar);

      const container = document.createElement("div");
      mainContent.appendChild(container);
      renderChunksOnly(container, chunks, data.keyword, "", true, counterEl, false);
    }

    function renderResult(data, initialKeyword) {
      mainContent.innerHTML = "";
      const chunks = data.chunks || [];

      const header = document.createElement("div");
      header.className = "doc-header";

      const top = document.createElement("div");
      top.className = "doc-header-top";
      const h2 = document.createElement("h2");
      h2.textContent = data.match_type === "chunk"
        ? `${data.query} (chunk of ${data.doc_id})`
        : data.doc_id;
      top.appendChild(h2);

      if (data.match_type === "chunk" && data.doc_id) {
        const viewAllBtn = document.createElement("button");
        viewAllBtn.className = "secondary";
        viewAllBtn.textContent = `View all chunks in ${data.doc_id}`;
        viewAllBtn.addEventListener("click", () => {
          docInput.value = data.doc_id;
          lookup(data.doc_id, filterInput.value.trim());
        });
        top.appendChild(viewAllBtn);
      }
      header.appendChild(top);

      const totalWords = chunks.reduce((acc, c) => acc + c.word_count, 0);
      const statsRow = document.createElement("div");
      statsRow.className = "stats-row";

      const addBadge = (text, extraClass = "") => {
        const b = document.createElement("span");
        b.className = "badge" + (extraClass ? " " + extraClass : "");
        b.textContent = text;
        statsRow.appendChild(b);
      };

      addBadge(`${chunks.length} chunk${chunks.length === 1 ? "" : "s"}`);
      addBadge(`${totalWords} words total`);
      const sharedMeta = data.shared_metadata || {};
      if (sharedMeta.source) addBadge(`source: ${sharedMeta.source}`);
      for (const [k, v] of Object.entries(sharedMeta)) {
        if (k === "source" || k === "doc_id" || k === "corpus") continue;
        const extra = k === "status" ? `status-${String(v).toLowerCase()}` : "";
        addBadge(`${k}: ${v}`, extra);
      }
      header.appendChild(statsRow);
      mainContent.appendChild(header);

      const toolbar = document.createElement("div");
      toolbar.className = "chunk-toolbar";

      const keywordBar = document.createElement("div");
      keywordBar.className = "keyword-bar";

      const filterInput = document.createElement("input");
      filterInput.type = "text";
      filterInput.placeholder = "Highlight keyword in this doc...";
      filterInput.value = initialKeyword || "";
      keywordBar.appendChild(filterInput);

      const counterEl = document.createElement("span");
      counterEl.className = "match-counter";

      const prevBtn = document.createElement("button");
      prevBtn.className = "secondary";
      prevBtn.textContent = "↑ Prev";
      prevBtn.addEventListener("click", () => focusMark(activeMarkIndex - 1, counterEl));

      const nextBtn = document.createElement("button");
      nextBtn.className = "secondary";
      nextBtn.textContent = "↓ Next";
      nextBtn.addEventListener("click", () => focusMark(activeMarkIndex + 1, counterEl));

      const toggleLabel = document.createElement("label");
      toggleLabel.className = "filter-toggle";
      const onlyMatchingCheck = document.createElement("input");
      onlyMatchingCheck.type = "checkbox";
      toggleLabel.appendChild(onlyMatchingCheck);
      toggleLabel.appendChild(document.createTextNode("Only matching chunks"));

      keywordBar.appendChild(prevBtn);
      keywordBar.appendChild(nextBtn);
      keywordBar.appendChild(counterEl);
      keywordBar.appendChild(toggleLabel);
      toolbar.appendChild(keywordBar);

      const copyAllBtn = document.createElement("button");
      copyAllBtn.className = "secondary";
      copyAllBtn.textContent = "Copy all chunk text";
      copyAllBtn.addEventListener("click", async () => {
        const combined = chunks.map((c) => `--- ${c.id} ---\n${c.text}`).join("\n\n");
        await navigator.clipboard.writeText(combined);
        copyAllBtn.textContent = "Copied!";
        setTimeout(() => (copyAllBtn.textContent = "Copy all chunk text"), 1200);
      });
      toolbar.appendChild(copyAllBtn);
      mainContent.appendChild(toolbar);

      const chunksContainer = document.createElement("div");
      mainContent.appendChild(chunksContainer);

      const refreshChunks = (autoScrollFirst) => {
        renderChunksOnly(
          chunksContainer,
          chunks,
          filterInput.value.trim(),
          data.query,
          onlyMatchingCheck.checked,
          counterEl,
          autoScrollFirst
        );
      };

      filterInput.addEventListener("input", () => refreshChunks(true));
      filterInput.addEventListener("keydown", (e) => {
        if (e.key === "Enter") {
          e.preventDefault();
          focusMark(e.shiftKey ? activeMarkIndex - 1 : activeMarkIndex + 1, counterEl);
        }
      });
      onlyMatchingCheck.addEventListener("change", () => refreshChunks(false));

      refreshChunks(Boolean(initialKeyword));
    }

    function renderChunksOnly(
      container,
      chunks,
      keyword,
      exactQuery,
      onlyMatching,
      counterEl,
      autoScrollFirst
    ) {
      container.innerHTML = "";
      activeMarks = [];
      activeMarkIndex = -1;

      const visible = keyword && onlyMatching
        ? chunks.filter((c) => c.text.toLowerCase().includes(keyword.toLowerCase()))
        : chunks;

      if (!visible.length) {
        if (counterEl) counterEl.textContent = "0 matches";
        const empty = document.createElement("div");
        empty.className = "empty-state";
        empty.textContent = `No chunks contain "${keyword}".`;
        container.appendChild(empty);
        return;
      }

      for (const chunk of visible) {
        const matchesInChunk = keyword ? countOccurrences(chunk.text, keyword) : 0;
        const card = document.createElement("div");
        card.className =
          "chunk-card" +
          (chunk.id === exactQuery ? " highlighted" : "") +
          (matchesInChunk > 0 ? " has-match" : "");

        const cardHeader = document.createElement("div");
        cardHeader.className = "chunk-card-header";

        const left = document.createElement("div");
        const idSpan = document.createElement("span");
        idSpan.className = "chunk-id";
        idSpan.textContent = chunk.id;
        left.appendChild(idSpan);

        const infoSpan = document.createElement("span");
        infoSpan.className = "chunk-meta-inline";
        const idxLabel = chunk.metadata && chunk.metadata.chunk_index !== undefined
          ? `chunk #${chunk.metadata.chunk_index}`
          : "chunk";
        infoSpan.textContent = `  ·  ${idxLabel}  ·  ${chunk.word_count} words  ·  ${chunk.char_count} chars`;
        left.appendChild(infoSpan);

        if (matchesInChunk > 0) {
          const pill = document.createElement("span");
          pill.className = "match-pill";
          pill.textContent = `${matchesInChunk} match${matchesInChunk === 1 ? "" : "es"}`;
          left.appendChild(pill);
        }
        cardHeader.appendChild(left);

        const actions = document.createElement("div");
        actions.style.display = "flex";
        actions.style.gap = "6px";

        const chunkDocId = chunk.metadata && chunk.metadata.doc_id;
        if (chunkDocId && chunkDocId !== activeDocId) {
          const openDocBtn = document.createElement("button");
          openDocBtn.className = "secondary";
          openDocBtn.textContent = `Open ${chunkDocId}`;
          openDocBtn.addEventListener("click", () => {
            docInput.value = chunkDocId;
            lookup(chunkDocId, keyword);
          });
          actions.appendChild(openDocBtn);
        }

        const copyBtn = document.createElement("button");
        copyBtn.className = "secondary";
        copyBtn.textContent = "Copy";
        copyBtn.addEventListener("click", async () => {
          await navigator.clipboard.writeText(chunk.text);
          copyBtn.textContent = "Copied!";
          setTimeout(() => (copyBtn.textContent = "Copy"), 1200);
        });
        actions.appendChild(copyBtn);
        cardHeader.appendChild(actions);
        card.appendChild(cardHeader);

        const body = document.createElement("div");
        body.className = "chunk-body";
        appendHighlightedText(body, chunk.text, keyword);
        card.appendChild(body);

        const details = document.createElement("details");
        details.className = "meta-details";
        const summary = document.createElement("summary");
        summary.textContent = "Metadata";
        details.appendChild(summary);
        const pre = document.createElement("pre");
        pre.textContent = JSON.stringify(chunk.metadata || {}, null, 2);
        details.appendChild(pre);
        card.appendChild(details);

        container.appendChild(card);
      }

      activeMarks = Array.from(container.querySelectorAll("mark"));
      if (counterEl) {
        if (!keyword) {
          counterEl.textContent = "";
        } else if (!activeMarks.length) {
          counterEl.textContent = "0 matches";
        } else if (autoScrollFirst) {
          focusMark(0, counterEl);
        } else {
          counterEl.textContent = `${activeMarks.length} match${activeMarks.length === 1 ? "" : "es"}`;
        }
      }
    }

    document.getElementById("lookupForm").addEventListener("submit", (e) => {
      e.preventDefault();
      lookup(docInput.value, globalKeywordInput.value.trim());
    });
    document.getElementById("keywordSearchForm").addEventListener("submit", (e) => {
      e.preventDefault();
      searchKeywordEverywhere(globalKeywordInput.value);
    });
    sidebarFilter.addEventListener("input", renderSidebar);

    loadDocsList().catch((err) => {
      collectionInfo.textContent = "Failed to load collection";
      mainContent.innerHTML = `<div class="error-banner">${err}</div>`;
    });
  </script>
</body>
</html>
"""


def build_doc_index(collection: Any) -> dict[str, Any]:
    """Return summary metadata for every doc_id stored in the collection."""
    records = collection.get(include=["metadatas"])
    ids = records.get("ids") or []
    metadatas = records.get("metadatas") or []

    docs_by_id: dict[str, dict[str, Any]] = {}
    for chunk_id, raw_meta in zip(ids, metadatas):
        meta = raw_meta or {}
        doc_id = str(meta.get("doc_id") or chunk_id)
        entry = docs_by_id.get(doc_id)
        if entry is None:
            entry = {
                "doc_id": doc_id,
                "source": meta.get("source", ""),
                "status": meta.get("status", ""),
                "environment": meta.get("environment", ""),
                "chunk_count": 0,
            }
            docs_by_id[doc_id] = entry
        entry["chunk_count"] += 1

    sorted_docs = sorted(docs_by_id.values(), key=lambda item: item["doc_id"])
    return {
        "collection": collection.name,
        "doc_count": len(sorted_docs),
        "total_chunks": len(ids),
        "docs": sorted_docs,
    }


def lookup_chunks(collection: Any, identifier: str) -> dict[str, Any] | None:
    """Look up all chunks for a doc_id, or a single chunk by exact chunk ID."""
    query = identifier.strip()
    if not query:
        return None

    result = collection.get(
        where={"doc_id": query},
        include=["documents", "metadatas"],
    )
    match_type = "doc"

    if not result.get("ids"):
        result = collection.get(
            ids=[query],
            include=["documents", "metadatas"],
        )
        match_type = "chunk"

    ids = result.get("ids") or []
    documents = result.get("documents") or []
    metadatas = result.get("metadatas") or []
    if not ids:
        return None

    chunks = []
    for chunk_id, text, raw_meta in zip(ids, documents, metadatas):
        meta = raw_meta or {}
        chunk_text = text or ""
        chunks.append(
            {
                "id": chunk_id,
                "text": chunk_text,
                "metadata": meta,
                "word_count": len(chunk_text.split()),
                "char_count": len(chunk_text),
            }
        )

    chunks.sort(
        key=lambda item: (
            int(item["metadata"].get("chunk_index", 0))
            if str(item["metadata"].get("chunk_index", "")).isdigit()
            else 0,
            item["id"],
        )
    )

    first_meta = chunks[0]["metadata"]
    shared_metadata = {
        key: value
        for key, value in first_meta.items()
        if key != "chunk_index"
    }
    return {
        "query": query,
        "match_type": match_type,
        "doc_id": str(first_meta.get("doc_id", query)),
        "chunk_count": len(chunks),
        "shared_metadata": shared_metadata,
        "chunks": chunks,
    }


def search_chunks(collection: Any, keyword: str) -> dict[str, Any]:
    """Case-insensitive keyword search across all chunks stored in ChromaDB."""
    needle = keyword.strip()
    lower_needle = needle.casefold()
    records = collection.get(include=["documents", "metadatas"])
    ids = records.get("ids") or []
    documents = records.get("documents") or []
    metadatas = records.get("metadatas") or []

    matched_chunks = []
    matched_docs: set[str] = set()
    total_matches = 0

    for chunk_id, text, raw_meta in zip(ids, documents, metadatas):
        chunk_text = text or ""
        lower_text = chunk_text.casefold()
        count = 0
        start = 0
        while True:
            idx = lower_text.find(lower_needle, start)
            if idx == -1:
                break
            count += 1
            start = idx + len(lower_needle)

        if count == 0:
            continue

        meta = raw_meta or {}
        doc_id = str(meta.get("doc_id") or chunk_id)
        matched_docs.add(doc_id)
        total_matches += count
        matched_chunks.append(
            {
                "id": chunk_id,
                "text": chunk_text,
                "metadata": meta,
                "word_count": len(chunk_text.split()),
                "char_count": len(chunk_text),
                "match_count": count,
            }
        )

    matched_chunks.sort(
        key=lambda item: (
            -item["match_count"],
            str(item["metadata"].get("doc_id", "")),
            int(item["metadata"].get("chunk_index", 0))
            if str(item["metadata"].get("chunk_index", "")).isdigit()
            else 0,
        )
    )
    return {
        "keyword": needle,
        "total_matches": total_matches,
        "doc_count": len(matched_docs),
        "chunks": matched_chunks,
    }


def make_handler(collection: Any) -> type[BaseHTTPRequestHandler]:
    class InspectorHandler(BaseHTTPRequestHandler):
        def _send_bytes(
            self, body: bytes, content_type: str, status: int = HTTPStatus.OK
        ) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _send_json(self, payload: dict[str, Any], status: int = HTTPStatus.OK) -> None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self._send_bytes(body, "application/json; charset=utf-8", status=status)

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            if parsed.path in {"/", "/index.html"}:
                self._send_bytes(
                    HTML_PAGE.encode("utf-8"),
                    "text/html; charset=utf-8",
                )
                return

            if parsed.path == "/api/docs":
                self._send_json(build_doc_index(collection))
                return

            if parsed.path == "/api/lookup":
                params = parse_qs(parsed.query)
                identifier = (params.get("id") or [""])[0].strip()
                if not identifier:
                    self._send_json(
                        {"error": "Provide a non-empty 'id' query parameter."},
                        status=HTTPStatus.BAD_REQUEST,
                    )
                    return

                data = lookup_chunks(collection, identifier)
                if data is None:
                    self._send_json(
                        {
                            "error": (
                                f"No document or chunk found in '{collection.name}' "
                                f"matching '{identifier}'."
                            )
                        },
                        status=HTTPStatus.NOT_FOUND,
                    )
                    return

                self._send_json(data)
                return

            if parsed.path == "/api/search":
                params = parse_qs(parsed.query)
                keyword = (params.get("q") or [""])[0].strip()
                if not keyword:
                    self._send_json(
                        {"error": "Provide a non-empty 'q' query parameter."},
                        status=HTTPStatus.BAD_REQUEST,
                    )
                    return

                self._send_json(search_chunks(collection, keyword))
                return

            self._send_json({"error": "Not found"}, status=HTTPStatus.NOT_FOUND)

        def log_message(self, format: str, *args: Any) -> None:
            # Keep terminal output quiet except for startup info.
            return

    return InspectorHandler


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Open a local browser UI to inspect documents and chunks in ChromaDB."
    )
    parser.add_argument(
        "--chroma-dir",
        type=Path,
        default=CHROMA_DIR,
        help=f"Path to persistent ChromaDB directory (default: {CHROMA_DIR}).",
    )
    parser.add_argument(
        "--collection",
        type=str,
        default=COLLECTION_NAME,
        help=f"Chroma collection name (default: {COLLECTION_NAME}).",
    )
    parser.add_argument(
        "--host",
        type=str,
        default="127.0.0.1",
        help="Host to bind to (default: 127.0.0.1).",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8765,
        help="Port to serve on (default: 8765).",
    )
    parser.add_argument(
        "--no-open",
        action="store_true",
        help="Do not automatically open the browser tab on startup.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    client = chromadb.PersistentClient(path=str(args.chroma_dir))
    collection = client.get_collection(name=args.collection)

    server = ThreadingHTTPServer((args.host, args.port), make_handler(collection))
    url = f"http://{args.host}:{args.port}"
    print(f"ChromaDB Inspector running at {url}", flush=True)
    print(f"Chroma dir: {args.chroma_dir} | Collection: {args.collection}", flush=True)
    print("Press Ctrl+C to stop.", flush=True)

    if not args.no_open:
        webbrowser.open(url)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping ChromaDB Inspector.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
