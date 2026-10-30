"""
Interactive HTML report generator for Grand Mobile Localization QA.
Generates a standalone, beautiful report with search, filtering, and metrics.
"""

import json
from datetime import datetime, timezone
from typing import List, Dict, Any
from .models import Finding


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Grand Mobile × Qazaq Loc QA Report</title>
  <style>
    :root {
      --bg: #0b0f19;
      --card-bg: #131b2e;
      --card-border: #1e293b;
      --text-main: #f1f5f9;
      --text-muted: #94a3b8;
      --primary: #0284c7;
      --primary-glow: rgba(2, 132, 199, 0.25);
      --accent: #38bdf8;
      --success: #10b981;
      --warning: #f59e0b;
      --danger: #ef4444;
      --badge-high: #ef4444;
      --badge-med: #f59e0b;
      --badge-low: #3b82f6;
    }

    * { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif; }
    body { background-color: var(--bg); color: var(--text-main); line-height: 1.5; padding: 24px; min-height: 100vh; }
    .container { max-width: 1400px; margin: 0 auto; }

    header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding-bottom: 24px;
      border-bottom: 1px solid var(--card-border);
      margin-bottom: 24px;
      flex-wrap: wrap;
      gap: 16px;
    }
    .brand { display: flex; align-items: center; gap: 14px; }
    .logo-badge {
      background: linear-gradient(135deg, #0284c7, #38bdf8);
      color: #fff;
      font-weight: 800;
      font-size: 18px;
      padding: 10px 14px;
      border-radius: 10px;
      letter-spacing: 0.5px;
      box-shadow: 0 0 20px var(--primary-glow);
    }
    h1 { font-size: 24px; font-weight: 700; color: #fff; }
    .subtitle { color: var(--text-muted); font-size: 13px; }
    .meta-tag { font-size: 12px; color: var(--text-muted); background: #1e293b; padding: 6px 12px; border-radius: 20px; }

    /* KPI Grid */
    .kpi-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
      gap: 16px;
      margin-bottom: 28px;
    }
    .kpi-card {
      background: var(--card-bg);
      border: 1px solid var(--card-border);
      border-radius: 12px;
      padding: 18px 20px;
      transition: transform 0.2s, border-color 0.2s;
    }
    .kpi-card:hover { transform: translateY(-2px); border-color: var(--primary); }
    .kpi-title { font-size: 12px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px; color: var(--text-muted); }
    .kpi-value { font-size: 32px; font-weight: 800; margin-top: 6px; }
    .val-total { color: #fff; }
    .val-high { color: var(--danger); }
    .val-med { color: var(--warning); }
    .val-fix { color: var(--success); }

    /* Controls Bar */
    .controls {
      background: var(--card-bg);
      border: 1px solid var(--card-border);
      border-radius: 12px;
      padding: 16px 20px;
      margin-bottom: 24px;
      display: flex;
      flex-wrap: wrap;
      gap: 14px;
      align-items: center;
    }
    .search-box {
      flex: 1;
      min-width: 260px;
      position: relative;
    }
    .search-box input {
      width: 100%;
      background: #0b0f19;
      border: 1px solid var(--card-border);
      color: #fff;
      padding: 10px 14px;
      border-radius: 8px;
      font-size: 14px;
      outline: none;
      transition: border-color 0.2s;
    }
    .search-box input:focus { border-color: var(--primary); box-shadow: 0 0 10px var(--primary-glow); }
    
    select {
      background: #0b0f19;
      border: 1px solid var(--card-border);
      color: #fff;
      padding: 10px 14px;
      border-radius: 8px;
      font-size: 14px;
      outline: none;
      cursor: pointer;
    }
    select:focus { border-color: var(--primary); }

    /* Findings Table */
    .table-container {
      background: var(--card-bg);
      border: 1px solid var(--card-border);
      border-radius: 12px;
      overflow-x: auto;
    }
    table { width: 100%; border-collapse: collapse; text-align: left; }
    th {
      background: #172033;
      padding: 14px 18px;
      font-size: 12px;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.5px;
      color: var(--text-muted);
      border-bottom: 1px solid var(--card-border);
    }
    td {
      padding: 16px 18px;
      font-size: 14px;
      border-bottom: 1px solid rgba(255, 255, 255, 0.05);
      vertical-align: top;
    }
    tr:hover td { background: rgba(255, 255, 255, 0.02); }

    .key-badge {
      font-family: monospace;
      font-size: 13px;
      color: var(--accent);
      font-weight: 600;
      word-break: break-all;
    }
    .issue-badge {
      display: inline-block;
      padding: 4px 10px;
      border-radius: 6px;
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.5px;
    }
    .sev-high { background: rgba(239, 68, 68, 0.15); color: #ef4444; border: 1px solid rgba(239, 68, 68, 0.3); }
    .sev-medium { background: rgba(245, 158, 11, 0.15); color: #f59e0b; border: 1px solid rgba(245, 158, 11, 0.3); }
    .sev-low { background: rgba(59, 130, 246, 0.15); color: #3b82f6; border: 1px solid rgba(59, 130, 246, 0.3); }

    .type-pill {
      font-size: 12px;
      font-weight: 600;
      color: #e2e8f0;
      margin-bottom: 4px;
    }
    .text-box { margin-bottom: 6px; }
    .text-lbl { font-size: 11px; text-transform: uppercase; color: var(--text-muted); font-weight: 700; }
    .src-text { color: #94a3b8; }
    .tgt-text { color: #f87171; font-weight: 500; }
    .sug-text { color: #34d399; font-weight: 600; }
    .evidence-box {
      font-size: 12px;
      color: #cbd5e1;
      background: rgba(0, 0, 0, 0.25);
      padding: 8px 10px;
      border-radius: 6px;
      border-left: 3px solid var(--accent);
      margin-top: 4px;
    }

    .human-badge {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      background: rgba(16, 185, 129, 0.15);
      color: #10b981;
      padding: 2px 8px;
      border-radius: 4px;
      font-size: 11px;
      font-weight: 600;
    }

    .empty-state {
      padding: 60px 20px;
      text-align: center;
      color: var(--text-muted);
    }
  </style>
</head>
<body>
  <div class="container">
    <header>
      <div class="brand">
        <div class="logo-badge">GM × QA</div>
        <div>
          <h1>Qazaq Loc QA — Отчет аудита локализации</h1>
          <div class="subtitle">Grand Mobile • Decentrathon 6.0 • Верификация по Национальному корпусу (qazcorpus.kz) и словарю Тіл білімі институты (tbisozdik.kz)</div>
        </div>
      </div>
      <div class="meta-tag" id="gen-time">Сгенерировано: {{TIMESTAMP}}</div>
    </header>

    <div class="kpi-grid">
      <div class="kpi-card">
        <div class="kpi-title">Всего находок</div>
        <div class="kpi-value val-total" id="kpi-total">0</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-title">Критических (High)</div>
        <div class="kpi-value val-high" id="kpi-high">0</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-title">Предупреждений (Medium)</div>
        <div class="kpi-value val-med" id="kpi-med">0</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-title">Готово к исправлению</div>
        <div class="kpi-value val-fix" id="kpi-suggestions">0</div>
      </div>
    </div>

    <div class="controls">
      <div class="search-box">
        <input type="text" id="searchInput" placeholder="Поиск по ключу, тексту оригинала, переводу или ошибке...">
      </div>
      <select id="typeFilter">
        <option value="ALL">Все типы ошибок</option>
        <option value="untranslated">untranslated</option>
        <option value="same_as_source">same_as_source</option>
        <option value="placeholder_mismatch">placeholder_mismatch</option>
        <option value="plural_mismatch">plural_mismatch</option>
        <option value="glossary_violation">glossary_violation</option>
        <option value="length_overflow">length_overflow</option>
        <option value="machine_translation_suspect">machine_translation_suspect</option>
        <option value="inconsistent_term">inconsistent_term</option>
        <option value="suffix_harmony">suffix_harmony</option>
        <option value="orthography">orthography</option>
        <option value="wrong_language">wrong_language</option>
      </select>
      <select id="severityFilter">
        <option value="ALL">Любая важность</option>
        <option value="high">High (Критично)</option>
        <option value="medium">Medium (Средне)</option>
        <option value="low">Low (Низко)</option>
      </select>
    </div>

    <div class="table-container">
      <table id="findingsTable">
        <thead>
          <tr>
            <th style="width: 220px;">Ключ / Важность</th>
            <th style="width: 180px;">Тип ошибки</th>
            <th>Исходник (RU) & Перевод (KK)</th>
            <th style="width: 280px;">Предложение (Fix) & Обоснование</th>
            <th style="width: 110px;">Проверка</th>
          </tr>
        </thead>
        <tbody id="findingsBody">
        </tbody>
      </table>
      <div id="emptyState" class="empty-state" style="display: none;">
        Находок по заданному фильтру не обнаружено.
      </div>
    </div>
  </div>

  <script>
    const FINDINGS_DATA = {{FINDINGS_JSON}};

    function initDashboard() {
      // KPI numbers
      document.getElementById("kpi-total").innerText = FINDINGS_DATA.length;
      document.getElementById("kpi-high").innerText = FINDINGS_DATA.filter(f => f.severity === "high").length;
      document.getElementById("kpi-med").innerText = FINDINGS_DATA.filter(f => f.severity === "medium").length;
      document.getElementById("kpi-suggestions").innerText = FINDINGS_DATA.filter(f => f.suggestion && f.suggestion.trim() !== "").length;

      renderTable();

      document.getElementById("searchInput").addEventListener("input", renderTable);
      document.getElementById("typeFilter").addEventListener("change", renderTable);
      document.getElementById("severityFilter").addEventListener("change", renderTable);
    }

    function renderTable() {
      const query = document.getElementById("searchInput").value.toLowerCase().trim();
      const typeFilter = document.getElementById("typeFilter").value;
      const sevFilter = document.getElementById("severityFilter").value;

      const tbody = document.getElementById("findingsBody");
      tbody.innerHTML = "";

      const filtered = FINDINGS_DATA.filter(item => {
        if (typeFilter !== "ALL" && item.issue_type !== typeFilter) return false;
        if (sevFilter !== "ALL" && item.severity !== sevFilter) return false;
        if (query) {
          const matchKey = item.key.toLowerCase().includes(query);
          const matchSrc = item.source.toLowerCase().includes(query);
          const matchTgt = item.target.toLowerCase().includes(query);
          const matchEv = item.evidence.toLowerCase().includes(query);
          const matchSug = (item.suggestion || "").toLowerCase().includes(query);
          if (!matchKey && !matchSrc && !matchTgt && !matchEv && !matchSug) return false;
        }
        return true;
      });

      if (filtered.length === 0) {
        document.getElementById("emptyState").style.display = "block";
      } else {
        document.getElementById("emptyState").style.display = "none";
      }

      filtered.forEach(item => {
        const tr = document.createElement("tr");

        const sevClass = "sev-" + item.severity.toLowerCase();

        // Extract a representative clean word for dictionary/corpus links
        const cleanRefText = (item.suggestion || item.target || item.source || "").replace(/[{}\\[\\]<>.,:;!?'"()]/g, " ").trim();
        const refWord = cleanRefText.split(/\\s+/)[0] || "";
        const sozdikUrl = refWord ? `https://tbisozdik.kz/indexSoz.php?soz=${encodeURIComponent(refWord)}` : "https://tbisozdik.kz/";
        const corpusUrl = refWord ? `https://qazcorpus.kz/_negizgi-korpus/index1.php?soz=${encodeURIComponent(refWord)}` : "https://qazcorpus.kz/";

        tr.innerHTML = `
          <td>
            <div class="key-badge">${escapeHtml(item.key)}</div>
            <div style="margin-top: 6px;">
              <span class="issue-badge ${sevClass}">${item.severity.toUpperCase()}</span>
              <span style="font-size: 11px; color: var(--text-muted); margin-left: 4px;">conf: ${(item.confidence * 100).toFixed(0)}%</span>
            </div>
          </td>
          <td>
            <div class="type-pill">${escapeHtml(item.issue_type)}</div>
          </td>
          <td>
            <div class="text-box">
              <span class="text-lbl">RU:</span>
              <span class="src-text">${escapeHtml(item.source)}</span>
            </div>
            <div class="text-box">
              <span class="text-lbl">KK:</span>
              <span class="tgt-text">${escapeHtml(item.target || "(пусто)")}</span>
            </div>
          </td>
          <td>
            ${item.suggestion ? `
              <div class="text-box">
                <span class="text-lbl" style="color: #34d399;">FIX:</span>
                <span class="sug-text">${escapeHtml(item.suggestion)}</span>
              </div>
            ` : '<div style="color: var(--text-muted); font-size: 12px;">Требуется ручной ввод</div>'}
            <div class="evidence-box">${escapeHtml(item.evidence)}</div>
            ${refWord ? `
              <div style="margin-top: 6px; display: flex; gap: 6px; flex-wrap: wrap;">
                <a href="${sozdikUrl}" target="_blank" rel="noopener noreferrer" style="font-size: 11px; color: #38bdf8; text-decoration: none; background: rgba(56, 189, 248, 0.1); border: 1px solid rgba(56, 189, 248, 0.25); padding: 2px 7px; border-radius: 4px;">📖 Сөздік (tbisozdik)</a>
                <a href="${corpusUrl}" target="_blank" rel="noopener noreferrer" style="font-size: 11px; color: #a78bfa; text-decoration: none; background: rgba(167, 139, 250, 0.1); border: 1px solid rgba(167, 139, 250, 0.25); padding: 2px 7px; border-radius: 4px;">📚 Корпус (qazcorpus)</a>
              </div>
            ` : ''}
          </td>
          <td>
            ${item.reviewed_by_human ? `
              <span class="human-badge">✓ Носитель</span>
            ` : '<span style="color: var(--text-muted); font-size: 11px;">Авто</span>'}
          </td>
        `;

        tbody.appendChild(tr);
      });
    }

    function escapeHtml(str) {
      if (!str) return "";
      return String(str)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
    }

    document.addEventListener("DOMContentLoaded", initDashboard);
  </script>
</body>
</html>
"""


class HTMLReporter:
    """Renders interactive HTML report from QA findings."""

    @staticmethod
    def save(findings: List[Finding], filepath: str) -> None:
        findings_json = json.dumps([f.to_dict() for f in findings], ensure_ascii=False)
        timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

        html_content = HTML_TEMPLATE.replace("{{FINDINGS_JSON}}", findings_json)
        html_content = html_content.replace("{{TIMESTAMP}}", timestamp)

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(html_content)
