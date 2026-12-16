#!/usr/bin/env python3
"""Redesign the Master Data page (#/master-data) in SDLG Warranty Portal.

Replaces the cluttered, emoji-heavy AI-slop layout with a clean, high-craft
Industrial Precision enterprise workspace (Obsidian Slate + SDLG Amber):
- Single-row workspace header with right-aligned action buttons (no emojis/em-dashes)
- Unified 4-column horizontal KPI stat strip with hairline dividers (no cartoon icon boxes)
- Clean underline tab navigation with SDLG amber active indicator (no jarring blue pill)
- Compact, emoji-free unified search + filter + view switcher shell
- Removes the noisy blue Unit 360° Inspector banner (replaces with subtle inline meta hint)
- Refines Machine Unit cards & data table for crisp hierarchy and scanability
"""
from pathlib import Path
import sys

MASTER_REDESIGN_CSS = """
<style id="sdlg-master-redesign-v1">
/* === MASTER DATA INDUSTRIAL PRECISION REDESIGN === */
.master-root {
  max-width: 1380px !important;
  margin: 0 auto !important;
  padding: 20px 24px 48px !important;
  display: flex !important;
  flex-direction: column !important;
  gap: 16px !important;
}

/* 1. Clean Single-Row Header Band */
.master-header-band {
  display: flex !important;
  align-items: flex-end !important;
  justify-content: space-between !important;
  gap: 16px !important;
  flex-wrap: wrap !important;
  padding: 4px 0 2px !important;
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
}
.master-breadcrumb {
  display: inline-flex !important;
  align-items: center !important;
  gap: 6px !important;
  font-size: 11px !important;
  font-weight: 700 !important;
  letter-spacing: 0.08em !important;
  text-transform: uppercase !important;
  color: #64748b !important;
  margin-bottom: 4px !important;
}
.master-title {
  display: flex !important;
  align-items: center !important;
  gap: 10px !important;
  flex-wrap: wrap !important;
  margin: 0 !important;
  font-size: 24px !important;
  font-weight: 800 !important;
  color: #0f172a !important;
  line-height: 1.2 !important;
  letter-spacing: -0.02em !important;
}
.master-title-pill {
  display: inline-flex !important;
  align-items: center !important;
  padding: 3px 10px !important;
  border-radius: 6px !important;
  background: #fef3c7 !important;
  border: 1px solid #fde68a !important;
  color: #92400e !important;
  font-size: 12px !important;
  font-weight: 700 !important;
  letter-spacing: 0 !important;
}
.master-sub {
  margin: 4px 0 0 !important;
  font-size: 13px !important;
  color: #475569 !important;
  font-weight: 400 !important;
  line-height: 1.45 !important;
}
.master-header-actions {
  display: flex !important;
  align-items: center !important;
  gap: 8px !important;
  flex-wrap: wrap !important;
}

/* Clean Buttons */
.master-btn-action {
  display: inline-flex !important;
  align-items: center !important;
  justify-content: center !important;
  gap: 6px !important;
  height: 36px !important;
  padding: 0 13px !important;
  border-radius: 8px !important;
  border: 1px solid #cbd5e1 !important;
  background: #ffffff !important;
  color: #1e293b !important;
  font-size: 12.5px !important;
  font-weight: 600 !important;
  cursor: pointer !important;
  transition: background-color 0.14s ease, border-color 0.14s ease, color 0.14s ease, box-shadow 0.14s ease !important;
  box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04) !important;
  white-space: nowrap !important;
}
.master-btn-action:hover:not(:disabled) {
  background: #f8fafc !important;
  border-color: #94a3b8 !important;
  color: #0f172a !important;
}
.master-btn-action:disabled {
  opacity: 0.5 !important;
  cursor: not-allowed !important;
}
.master-btn-primary {
  background: #0f172a !important;
  border-color: #0f172a !important;
  color: #ffffff !important;
  font-weight: 700 !important;
}
.master-btn-primary:hover:not(:disabled) {
  background: #1e293b !important;
  border-color: #1e293b !important;
  color: #ffffff !important;
}
.master-btn-secondary-accent {
  background: #ffffff !important;
  border-color: #cbd5e1 !important;
  color: #0f172a !important;
}
.master-btn-secondary-accent:hover:not(:disabled) {
  background: #fffbeb !important;
  border-color: #f59e0b !important;
  color: #92400e !important;
}

/* 2. Unified 4-Column Stat Strip (Zero Floating Card Soup) */
.master-kpi-grid {
  display: grid !important;
  grid-template-columns: repeat(4, minmax(0, 1fr)) !important;
  gap: 0 !important;
  background: #ffffff !important;
  border: 1px solid #e2e8f0 !important;
  border-radius: 12px !important;
  overflow: hidden !important;
  box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04) !important;
}
@media (max-width: 820px) {
  .master-kpi-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
  }
}
.master-kpi-card {
  position: relative !important;
  display: flex !important;
  flex-direction: column !important;
  justify-content: space-between !important;
  align-items: flex-start !important;
  gap: 6px !important;
  padding: 14px 18px !important;
  background: #ffffff !important;
  border: none !important;
  border-right: 1px solid #e2e8f0 !important;
  border-radius: 0 !important;
  box-shadow: none !important;
  transition: background-color 0.14s ease !important;
}
.master-kpi-card:last-child {
  border-right: none !important;
}
.master-kpi-card.is-clickable {
  cursor: pointer !important;
}
.master-kpi-card.is-clickable:hover {
  background: #f8fafc !important;
}
.master-kpi-card.is-filter-active {
  background: #fffbeb !important;
  box-shadow: inset 0 -3px 0 0 #f59e0b !important;
}
.master-kpi-head {
  display: flex !important;
  align-items: center !important;
  gap: 7px !important;
}
.master-kpi-dot {
  width: 7px !important;
  height: 7px !important;
  border-radius: 999px !important;
  flex-shrink: 0 !important;
}
.master-kpi-label {
  font-size: 11px !important;
  font-weight: 700 !important;
  text-transform: uppercase !important;
  letter-spacing: 0.06em !important;
  color: #64748b !important;
  margin: 0 !important;
}
.master-kpi-val {
  font-size: 26px !important;
  font-weight: 800 !important;
  color: #0f172a !important;
  line-height: 1.15 !important;
  font-variant-numeric: tabular-nums !important;
  letter-spacing: -0.02em !important;
}
.master-kpi-icon {
  display: none !important;
}

/* 3. Clean Underline Tab Strip */
.master-nav-tabs {
  display: flex !important;
  align-items: center !important;
  gap: 4px !important;
  overflow-x: auto !important;
  padding: 0 2px !important;
  background: transparent !important;
  border: none !important;
  border-bottom: 1px solid #e2e8f0 !important;
  border-radius: 0 !important;
  box-shadow: none !important;
}
.master-nav-btn {
  position: relative !important;
  display: inline-flex !important;
  align-items: center !important;
  gap: 7px !important;
  padding: 10px 14px 11px !important;
  border: none !important;
  border-bottom: 2px solid transparent !important;
  border-radius: 6px 6px 0 0 !important;
  background: transparent !important;
  color: #475569 !important;
  font-size: 13px !important;
  font-weight: 600 !important;
  cursor: pointer !important;
  white-space: nowrap !important;
  transition: color 0.14s ease, background-color 0.14s ease, border-color 0.14s ease !important;
  margin-bottom: -1px !important;
}
.master-nav-btn:hover {
  color: #0f172a !important;
  background: rgba(15, 23, 42, 0.03) !important;
}
.master-nav-btn.active {
  background: transparent !important;
  color: #0f172a !important;
  font-weight: 700 !important;
  border-bottom: 2px solid #f59e0b !important;
  box-shadow: none !important;
}
.master-nav-badge {
  display: inline-flex !important;
  align-items: center !important;
  justify-content: center !important;
  padding: 1px 7px !important;
  border-radius: 999px !important;
  background: #f1f5f9 !important;
  color: #475569 !important;
  font-size: 11px !important;
  font-weight: 700 !important;
  font-variant-numeric: tabular-nums !important;
}
.master-nav-btn.active .master-nav-badge {
  background: #fef3c7 !important;
  color: #92400e !important;
}

/* 4. Integrated Command & Filter Shell */
.master-toolbar-panel {
  background: #ffffff !important;
  border: 1px solid #e2e8f0 !important;
  border-radius: 12px !important;
  padding: 0 !important;
  overflow: hidden !important;
  box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04) !important;
  display: flex !important;
  flex-direction: column !important;
  gap: 0 !important;
}
.master-toolbar-top {
  display: flex !important;
  align-items: center !important;
  justify-content: space-between !important;
  gap: 10px !important;
  flex-wrap: wrap !important;
  padding: 12px 14px !important;
  border-bottom: 1px solid #f1f5f9 !important;
}
.master-search-box {
  flex: 1 1 280px !important;
  min-width: 220px !important;
  position: relative !important;
}
.master-search-input {
  height: 36px !important;
  border-radius: 8px !important;
  border: 1px solid #cbd5e1 !important;
  background: #f8fafc !important;
  font-size: 13px !important;
  color: #0f172a !important;
  padding-left: 36px !important;
  padding-right: 34px !important;
  transition: background-color 0.14s ease, border-color 0.14s ease, box-shadow 0.14s ease !important;
}
.master-search-input:focus {
  background: #ffffff !important;
  border-color: #0f172a !important;
  box-shadow: 0 0 0 3px rgba(15, 23, 42, 0.08) !important;
  outline: none !important;
}
.master-toolbar-actions {
  display: flex !important;
  align-items: center !important;
  gap: 7px !important;
  flex-wrap: wrap !important;
}
.master-select-filter {
  height: 36px !important;
  padding: 0 28px 0 10px !important;
  border-radius: 8px !important;
  border: 1px solid #cbd5e1 !important;
  background-color: #ffffff !important;
  color: #1e293b !important;
  font-size: 12.5px !important;
  font-weight: 600 !important;
  cursor: pointer !important;
}
.master-select-filter:hover {
  border-color: #94a3b8 !important;
}

/* Compact Filter Strip */
.master-filter-bar {
  display: flex !important;
  flex-direction: column !important;
  gap: 8px !important;
  padding: 10px 14px !important;
  background: #f8fafc !important;
}
.master-filter-row {
  display: flex !important;
  align-items: center !important;
  justify-content: space-between !important;
  gap: 10px !important;
  flex-wrap: wrap !important;
}
.master-filter-chips-group {
  display: flex !important;
  align-items: center !important;
  gap: 6px !important;
  flex-wrap: wrap !important;
}
.master-filter-heading {
  font-size: 11px !important;
  font-weight: 700 !important;
  text-transform: uppercase !important;
  letter-spacing: 0.05em !important;
  color: #64748b !important;
  margin-right: 2px !important;
}
.master-filter-chip {
  display: inline-flex !important;
  align-items: center !important;
  gap: 5px !important;
  height: 28px !important;
  padding: 0 10px !important;
  border-radius: 6px !important;
  border: 1px solid #e2e8f0 !important;
  background: #ffffff !important;
  color: #334155 !important;
  font-size: 12px !important;
  font-weight: 600 !important;
  cursor: pointer !important;
  transition: all 0.12s ease !important;
}
.master-filter-chip:hover {
  border-color: #94a3b8 !important;
  color: #0f172a !important;
}
.master-filter-chip.active {
  background: #0f172a !important;
  border-color: #0f172a !important;
  color: #ffffff !important;
  box-shadow: none !important;
}
.master-filter-chip.anomaly-active {
  background: #991b1b !important;
  border-color: #991b1b !important;
  color: #ffffff !important;
}
.anomaly-count-pill {
  display: inline-flex !important;
  align-items: center !important;
  padding: 0 6px !important;
  border-radius: 999px !important;
  background: #fee2e2 !important;
  color: #b91c1c !important;
  font-size: 10.5px !important;
  font-weight: 700 !important;
  font-variant-numeric: tabular-nums !important;
}
.master-filter-chip.anomaly-active .anomaly-count-pill {
  background: rgba(255, 255, 255, 0.2) !important;
  color: #ffffff !important;
}
.master-chip-divider {
  color: #cbd5e1 !important;
  margin: 0 4px !important;
  font-weight: 400 !important;
}

/* Compact Inline Meta & View Switcher Row (Replaces Noisy Blue Banner) */
.master-inspector-bar {
  display: flex !important;
  align-items: center !important;
  justify-content: space-between !important;
  gap: 12px !important;
  flex-wrap: wrap !important;
  padding: 2px 2px !important;
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
}
.master-unit-hint {
  display: inline-flex !important;
  align-items: center !important;
  gap: 8px !important;
  padding: 0 !important;
  background: transparent !important;
  border: none !important;
  color: #475569 !important;
  font-size: 12px !important;
  font-weight: 500 !important;
}
.master-unit-hint strong {
  color: #0f172a !important;
  font-weight: 700 !important;
}
.master-view-toggle {
  display: inline-flex !important;
  align-items: center !important;
  padding: 3px !important;
  background: #e2e8f0 !important;
  border-radius: 8px !important;
  border: none !important;
  gap: 2px !important;
}
.master-view-toggle-btn {
  display: inline-flex !important;
  align-items: center !important;
  gap: 5px !important;
  height: 28px !important;
  padding: 0 11px !important;
  border: none !important;
  border-radius: 6px !important;
  background: transparent !important;
  color: #475569 !important;
  font-size: 12px !important;
  font-weight: 600 !important;
  cursor: pointer !important;
  transition: all 0.12s ease !important;
}
.master-view-toggle-btn.active {
  background: #ffffff !important;
  color: #0f172a !important;
  font-weight: 700 !important;
  box-shadow: 0 1px 2px rgba(15, 23, 42, 0.08) !important;
}

/* 5. High-Craft Machine Cards */
.master-unit-grid {
  display: grid !important;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)) !important;
  gap: 14px !important;
}
.master-unit-card {
  background: #ffffff !important;
  border: 1px solid #e2e8f0 !important;
  border-radius: 12px !important;
  padding: 15px 16px 13px !important;
  box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03) !important;
  transition: border-color 0.14s ease, box-shadow 0.14s ease, transform 0.14s ease !important;
  display: flex !important;
  flex-direction: column !important;
  gap: 11px !important;
}
.master-unit-card:hover {
  border-color: #94a3b8 !important;
  box-shadow: 0 6px 18px rgba(15, 23, 42, 0.07) !important;
  transform: translateY(-1px) !important;
}
.master-unit-card-header {
  display: flex !important;
  align-items: center !important;
  justify-content: space-between !important;
  gap: 8px !important;
}
.master-unit-model-name {
  font-size: 15px !important;
  font-weight: 800 !important;
  color: #0f172a !important;
  letter-spacing: -0.01em !important;
}
.master-unit-type-tag {
  font-size: 11px !important;
  font-weight: 600 !important;
  color: #475569 !important;
  background: #f1f5f9 !important;
  border: 1px solid #e2e8f0 !important;
  padding: 1px 7px !important;
  border-radius: 5px !important;
}
.sdlg-dga-tier-badge {
  font-size: 10.5px !important;
  font-weight: 700 !important;
  padding: 2px 7px !important;
  border-radius: 5px !important;
}
.master-unit-vin-block {
  display: flex !important;
  align-items: center !important;
  justify-content: space-between !important;
  gap: 8px !important;
  padding: 8px 10px !important;
  background: #f8fafc !important;
  border: 1px solid #e2e8f0 !important;
  border-radius: 8px !important;
}
.master-unit-vin-label {
  font-size: 10px !important;
  font-weight: 700 !important;
  letter-spacing: 0.06em !important;
  color: #64748b !important;
  text-transform: uppercase !important;
}
.master-unit-vin-code {
  font-family: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace !important;
  font-size: 13px !important;
  font-weight: 700 !important;
  color: #0f172a !important;
  letter-spacing: 0.01em !important;
}
.master-copy-btn {
  height: 24px !important;
  padding: 0 8px !important;
  border-radius: 5px !important;
  border: 1px solid #cbd5e1 !important;
  background: #ffffff !important;
  color: #334155 !important;
  font-size: 11px !important;
  font-weight: 600 !important;
  cursor: pointer !important;
}
.master-copy-btn:hover {
  border-color: #0f172a !important;
  color: #0f172a !important;
}
.master-unit-meta-box {
  display: flex !important;
  flex-direction: column !important;
  gap: 4px !important;
  padding: 0 !important;
  background: transparent !important;
  border: none !important;
}
.master-unit-meta-row {
  display: flex !important;
  align-items: baseline !important;
  justify-content: space-between !important;
  gap: 10px !important;
  font-size: 12px !important;
}
.master-unit-meta-label {
  font-size: 11px !important;
  font-weight: 600 !important;
  color: #64748b !important;
  text-transform: uppercase !important;
  letter-spacing: 0.04em !important;
  flex-shrink: 0 !important;
}
.master-unit-meta-val {
  font-size: 12.5px !important;
  font-weight: 600 !important;
  color: #0f172a !important;
  text-align: right !important;
  overflow: hidden !important;
  text-overflow: ellipsis !important;
  white-space: nowrap !important;
}
.master-unit-meta-val.is-empty {
  color: #94a3b8 !important;
  font-weight: 500 !important;
}
.master-unit-dates-grid {
  display: grid !important;
  grid-template-columns: repeat(3, minmax(0, 1fr)) !important;
  gap: 6px !important;
  padding-top: 8px !important;
  border-top: 1px solid #f1f5f9 !important;
}
.master-date-box {
  background: #f8fafc !important;
  border: 1px solid #e2e8f0 !important;
  border-radius: 7px !important;
  padding: 6px 8px !important;
}
.master-date-lbl {
  font-size: 10px !important;
  font-weight: 700 !important;
  color: #64748b !important;
  text-transform: uppercase !important;
}
.master-date-val {
  font-family: 'JetBrains Mono', ui-monospace, monospace !important;
  font-size: 11.5px !important;
  font-weight: 700 !important;
  color: #0f172a !important;
}
.master-unit-warranty-grid {
  display: grid !important;
  grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
  gap: 8px !important;
}
.master-unit-warranty-col {
  background: #f8fafc !important;
  border: 1px solid #e2e8f0 !important;
  border-radius: 8px !important;
  padding: 7px 9px !important;
}
.master-unit-warranty-label {
  font-size: 10.5px !important;
  font-weight: 700 !important;
  color: #475569 !important;
  text-transform: uppercase !important;
  letter-spacing: 0.03em !important;
}
.master-unit-warranty-date {
  font-family: 'JetBrains Mono', ui-monospace, monospace !important;
  font-size: 12px !important;
  font-weight: 700 !important;
}
.master-unit-claim-banner {
  border-radius: 7px !important;
  padding: 6px 9px !important;
  font-size: 11.5px !important;
}
.master-unit-card-footer {
  display: flex !important;
  align-items: center !important;
  justify-content: space-between !important;
  padding-top: 8px !important;
  border-top: 1px solid #f1f5f9 !important;
  font-size: 11.5px !important;
}
.master-unit-footer-hint {
  color: #64748b !important;
  font-weight: 600 !important;
}
.master-unit-footer-cta {
  color: #0f172a !important;
  font-weight: 700 !important;
}

/* Crisp Table Shell */
.master-table-wrap {
  background: #ffffff !important;
  border: 1px solid #e2e8f0 !important;
  border-radius: 12px !important;
  overflow: auto !important;
  box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04) !important;
}
.master-table th {
  background: #f8fafc !important;
  color: #475569 !important;
  font-size: 11px !important;
  font-weight: 700 !important;
  text-transform: uppercase !important;
  letter-spacing: 0.05em !important;
  border-bottom: 1px solid #e2e8f0 !important;
  padding: 11px 12px !important;
}
.master-table td {
  padding: 10px 12px !important;
  border-bottom: 1px solid #f1f5f9 !important;
  color: #0f172a !important;
  font-size: 12.5px !important;
}
.master-table tbody tr:hover td {
  background: #f8fafc !important;
}
</style>
"""

REPLACEMENTS = [
    # 1. Clean Header Band (remove emoji & em-dash, add crisp pill, align buttons cleanly)
    (
        '''                    React.createElement("h1", { className: "master-title" },
                        React.createElement("span", null, MASTER_CONFIG[masterTab]?.icon || "📁"),
                        `Master Data — ${MASTER_CONFIG[masterTab]?.title || "Reference"}`),''',
        '''                    React.createElement("h1", { className: "master-title" },
                        "Master Data",
                        React.createElement("span", { className: "master-title-pill" }, MASTER_CONFIG[masterTab]?.title || "Reference")),'''
    ),
    (
        '''                React.createElement("div", { style: { display: "flex", gap: 8, alignItems: "center", flexWrap: "wrap" } },
                    masterTab === "machines" && isAdmin && React.createElement("button", {
                        onClick: syncMasterUnits,
                        disabled: masterLoading,
                        className: "master-btn-action",
                        style: { background: "#0f766e", color: "#fff", borderColor: "#0f766e" },
                        title: "Sinkronkan relasi Claim ↔ Master Unit aktif di Supabase"
                    }, masterLoading ? "Syncing…" : "🔗 Link Claim ↔ Unit"),
                    isAdmin && React.createElement("button", {
                        onClick: () => setShowMasterImportModal(true),
                        className: "master-btn-action",
                        title: "Import data massal via paste teks Excel / CSV"
                    }, "📥 Bulk Import Excel"),
                    isAdmin && React.createElement("button", {
                        onClick: openMasterNew,
                        className: "master-btn-action master-btn-primary"
                    }, `＋ Tambah ${MASTER_CONFIG[masterTab]?.singular || "Record"}`))),''',
        '''                React.createElement("div", { className: "master-header-actions" },
                    masterTab === "machines" && isAdmin && React.createElement("button", {
                        onClick: syncMasterUnits,
                        disabled: masterLoading,
                        className: "master-btn-action master-btn-secondary-accent",
                        title: "Sinkronkan relasi Claim ke Master Unit aktif di Supabase"
                    }, masterLoading ? "Syncing..." : "Link Claim - Unit"),
                    isAdmin && React.createElement("button", {
                        onClick: () => setShowMasterImportModal(true),
                        className: "master-btn-action",
                        title: "Import data massal via paste teks Excel / CSV"
                    }, "Import Excel"),
                    isAdmin && React.createElement("button", {
                        onClick: openMasterNew,
                        className: "master-btn-action master-btn-primary"
                    }, `+ Tambah ${MASTER_CONFIG[masterTab]?.singular || "Record"}`))),'''
    ),
    # 2. Clean KPI Strip labels with status dots (no emojis)
    (
        '''                        React.createElement("div", null,
                            React.createElement("div", { className: "master-kpi-label" }, "Total Unit Alat Berat"),
                            React.createElement("div", { className: "master-kpi-val" },
                                (masterCounts[masterTab] ?? masterRows.length).toLocaleString())),
                        React.createElement("div", { className: "master-kpi-icon" }, "🚜")),''',
        '''                        React.createElement("div", { className: "master-kpi-head" },
                            React.createElement("span", { className: "master-kpi-dot", style: { background: "#f59e0b" } }),
                            React.createElement("div", { className: "master-kpi-label" }, "Total Unit")),
                        React.createElement("div", { className: "master-kpi-val" },
                            (masterCounts[masterTab] ?? masterRows.length).toLocaleString())),'''
    ),
    (
        '''                        React.createElement("div", null,
                            React.createElement("div", { className: "master-kpi-label" }, "In Warranty (Aktif)"),
                            React.createElement("div", { className: "master-kpi-val", style: { color: "#047857" } },
                                machineWarrantyStats.inWarranty.toLocaleString())),
                        React.createElement("div", { className: "master-kpi-icon", style: { color: "#047857", background: "#f0fdf4" } }, "🛡️")),''',
        '''                        React.createElement("div", { className: "master-kpi-head" },
                            React.createElement("span", { className: "master-kpi-dot", style: { background: "#10b981" } }),
                            React.createElement("div", { className: "master-kpi-label" }, "In Warranty")),
                        React.createElement("div", { className: "master-kpi-val", style: { color: "#047857" } },
                            machineWarrantyStats.inWarranty.toLocaleString())),'''
    ),
    (
        '''                        React.createElement("div", null,
                            React.createElement("div", { className: "master-kpi-label" }, "Out of Warranty (OOW)"),
                            React.createElement("div", { className: "master-kpi-val", style: { color: "#b91c1c" } },
                                machineWarrantyStats.outOfWarranty.toLocaleString())),
                        React.createElement("div", { className: "master-kpi-icon", style: { color: "#b91c1c", background: "#fef2f2" } }, "⛔")),''',
        '''                        React.createElement("div", { className: "master-kpi-head" },
                            React.createElement("span", { className: "master-kpi-dot", style: { background: "#ef4444" } }),
                            React.createElement("div", { className: "master-kpi-label" }, "Out of Warranty")),
                        React.createElement("div", { className: "master-kpi-val", style: { color: "#b91c1c" } },
                            machineWarrantyStats.outOfWarranty.toLocaleString())),'''
    ),
    (
        '''                        React.createElement("div", null,
                            React.createElement("div", { className: "master-kpi-label" }, "Hasil Saring / Filter"),
                            React.createElement("div", { className: "master-kpi-val", style: { color: "#1d4ed8" } },
                                filteredMasterRows.length.toLocaleString())),
                        React.createElement("div", { className: "master-kpi-icon", style: { color: "#1d4ed8", background: "#eff6ff" } }, "🔍"))''',
        '''                        React.createElement("div", { className: "master-kpi-head" },
                            React.createElement("span", { className: "master-kpi-dot", style: { background: "#64748b" } }),
                            React.createElement("div", { className: "master-kpi-label" }, "Hasil Filter")),
                        React.createElement("div", { className: "master-kpi-val", style: { color: "#0f172a" } },
                            filteredMasterRows.length.toLocaleString()))'''
    ),
    # 3. Strip emojis from Tab Bar buttons
    (
        '''                    React.createElement("span", null, cfg.icon),
                    React.createElement("span", null, cfg.title),''',
        '''                    React.createElement("span", null, cfg.title),'''
    ),
    # 4. Strip emojis from Toolbar utility buttons & filter chips
    (
        '''                        }, "📋 Salin"),''',
        '''                        }, "Salin TSV"),'''
    ),
    (
        '''                        }, masterExporting ? "Mengunduh…" : "⬇ Excel"),''',
        '''                        }, masterExporting ? "Mengunduh..." : "Export Excel"),'''
    ),
    (
        '''                            }, "✓ Aktif"),''',
        '''                            }, "Aktif"),'''
    ),
    (
        '''                            }, "⏸ Nonaktif"),''',
        '''                            }, "Nonaktif"),'''
    ),
    (
        '''                            "⚠️ Butuh Perhatian",''',
        '''                            "Butuh Perhatian",'''
    ),
    (
        '''                            React.createElement("option", { value: "all" }, "📍 Semua Cabang Unit"),''',
        '''                            React.createElement("option", { value: "all" }, "Semua Cabang"),'''
    ),
    (
        '''                                    { id: "all", label: "Semua Garansi" },
                                    { id: "in_warranty", label: "🛡️ In Warranty" },
                                    { id: "out_of_warranty", label: "⛔ Out of Warranty" },
                                    { id: "pre_sale", label: "📦 Pre-Sale Yard" },
                                    { id: "contract", label: "📅 Garansi B/L 2026" }''',
        '''                                    { id: "all", label: "Semua" },
                                    { id: "in_warranty", label: "In Warranty" },
                                    { id: "out_of_warranty", label: "Out of Warranty" },
                                    { id: "pre_sale", label: "Pre-Sale Yard" },
                                    { id: "contract", label: "B/L 2026" }'''
    ),
    # 5. Replace noisy blue Unit 360 Inspector banner with clean inline meta + view toggle
    (
        '''                React.createElement("div", { className: "master-unit-hint" },
                    React.createElement("span", { style: { fontSize: 16, flexShrink: 0 } }, "💡"),
                    React.createElement("div", { style: { minWidth: 0 } },
                        React.createElement("strong", null, "Unit 360° Inspector: "),
                        "Klik kartu atau baris unit mana saja untuk membuka audit lengkap (Bill of Lading China→ID, Arrival Yard ITR, PDI, Sales Date, histori klaim garansi, dan Dynamics AX WO).")
                ),
                React.createElement("div", { className: "master-view-toggle" },
                    React.createElement("button", {
                        className: `master-view-toggle-btn ${masterViewMode === "cards" ? "active" : ""}`,
                        onClick: () => changeMasterViewMode("cards"),
                        title: "Tampilan Card Unit (Visual & Informatif)"
                    }, "⊞ Card Unit"),
                    React.createElement("button", {
                        className: `master-view-toggle-btn ${masterViewMode === "table" ? "active" : ""}`,
                        onClick: () => changeMasterViewMode("table"),
                        title: "Tampilan Tabel Kompak"
                    }, "☰ Tabel")
                )''',
        '''                React.createElement("div", { className: "master-unit-hint" },
                    React.createElement("strong", null, `${filteredMasterRows.length.toLocaleString()} unit`),
                    React.createElement("span", { style: { color: "#cbd5e1" } }, "|"),
                    React.createElement("span", null, "Klik kartu atau baris unit untuk membuka Unit 360° Inspector")
                ),
                React.createElement("div", { className: "master-view-toggle" },
                    React.createElement("button", {
                        className: `master-view-toggle-btn ${masterViewMode === "cards" ? "active" : ""}`,
                        onClick: () => changeMasterViewMode("cards"),
                        title: "Tampilan Kartu Unit"
                    }, "Kartu"),
                    React.createElement("button", {
                        className: `master-view-toggle-btn ${masterViewMode === "table" ? "active" : ""}`,
                        onClick: () => changeMasterViewMode("table"),
                        title: "Tampilan Tabel Kompak"
                    }, "Tabel")
                )'''
    ),
    # 6. Clean emoji clutter inside Machine Unit cards
    (
        '''                                        React.createElement("span", { className: "master-unit-warranty-label" }, "⭐ Key Parts OOW"),''',
        '''                                        React.createElement("span", { className: "master-unit-warranty-label" }, "Key Parts OOW"),'''
    ),
    (
        '''                                        React.createElement("span", { className: "master-unit-warranty-label" }, "🔧 Other Parts OOW"),''',
        '''                                        React.createElement("span", { className: "master-unit-warranty-label" }, "Other Parts OOW"),'''
    ),
    (
        '''                                        React.createElement("span", null, "⚠️"),''',
        '''                                        React.createElement("span", { style: { width: 6, height: 6, borderRadius: 999, background: "#d97706", flexShrink: 0 } }),'''
    ),
    # 7. Clean non-machines KPI strip (Customers, Branches, Dealers, Models, Parts Master)
    (
        """                        React.createElement("div", null,
                            React.createElement("div", { className: "master-kpi-label" }, `Total ${MASTER_CONFIG[masterTab]?.title}`),
                            React.createElement("div", { className: "master-kpi-val" },
                                (masterCounts[masterTab] ?? masterRows.length).toLocaleString())),
                        React.createElement("div", { className: "master-kpi-icon" }, MASTER_CONFIG[masterTab]?.icon || "📦")),""",
        """                        React.createElement("div", { className: "master-kpi-head" },
                            React.createElement("span", { className: "master-kpi-dot", style: { background: "#f59e0b" } }),
                            React.createElement("div", { className: "master-kpi-label" }, `Total ${MASTER_CONFIG[masterTab]?.title}`)),
                        React.createElement("div", { className: "master-kpi-val" },
                            (masterCounts[masterTab] ?? masterRows.length).toLocaleString())),"""
    ),
    (
        """                        React.createElement("div", null,
                            React.createElement("div", { className: "master-kpi-label" }, "Status Aktif"),
                            React.createElement("div", { className: "master-kpi-val", style: { color: "#047857" } },
                                masterRows.filter(r => r.is_active !== false).length.toLocaleString())),
                        React.createElement("div", { className: "master-kpi-icon", style: { color: "#047857", background: "#f0fdf4" } }, "✓")),""",
        """                        React.createElement("div", { className: "master-kpi-head" },
                            React.createElement("span", { className: "master-kpi-dot", style: { background: "#10b981" } }),
                            React.createElement("div", { className: "master-kpi-label" }, "Status Aktif")),
                        React.createElement("div", { className: "master-kpi-val", style: { color: "#047857" } },
                            masterRows.filter(r => r.is_active !== false).length.toLocaleString())),"""
    ),
    (
        """                        React.createElement("div", null,
                            React.createElement("div", { className: "master-kpi-label" }, "Status Nonaktif"),
                            React.createElement("div", { className: "master-kpi-val", style: { color: "#475569" } },
                                masterRows.filter(r => r.is_active === false).length.toLocaleString())),
                        React.createElement("div", { className: "master-kpi-icon", style: { color: "#475569" } }, "⏸")),""",
        """                        React.createElement("div", { className: "master-kpi-head" },
                            React.createElement("span", { className: "master-kpi-dot", style: { background: "#94a3b8" } }),
                            React.createElement("div", { className: "master-kpi-label" }, "Status Nonaktif")),
                        React.createElement("div", { className: "master-kpi-val", style: { color: "#475569" } },
                            masterRows.filter(r => r.is_active === false).length.toLocaleString())),"""
    ),
    (
        """                        React.createElement("div", null,
                            React.createElement("div", { className: "master-kpi-label" }, "Hasil Saring / Filter"),
                            React.createElement("div", { className: "master-kpi-val", style: { color: "#2563eb" } },
                                filteredMasterRows.length.toLocaleString())),
                        React.createElement("div", { className: "master-kpi-icon", style: { color: "#2563eb", background: "#eff6ff" } }, "🔍"))""",
        """                        React.createElement("div", { className: "master-kpi-head" },
                            React.createElement("span", { className: "master-kpi-dot", style: { background: "#64748b" } }),
                            React.createElement("div", { className: "master-kpi-label" }, "Hasil Filter")),
                        React.createElement("div", { className: "master-kpi-val", style: { color: "#0f172a" } },
                            filteredMasterRows.length.toLocaleString()))"""
    ),
    # 8. Replace em-dash placeholders on unit cards with standard hyphen
    (
        """                            const custName = hasCustomer ? String(custRaw) : "—";
                            const branchName = branchNameMap.get(row.branch_id) || "—";""",
        """                            const custName = hasCustomer ? String(custRaw) : "-";
                            const branchName = branchNameMap.get(row.branch_id) || "-";"""
    ),
]


def apply_to_file(path: Path) -> None:
    text = path.read_text(encoding="utf-8", errors="replace")
    applied = 0

    for old, new in REPLACEMENTS:
        if old in text:
            text = text.replace(old, new, 1)
            applied += 1

    if 'id="sdlg-master-redesign-v1"' not in text:
        if "</head>" in text:
            text = text.replace("</head>", MASTER_REDESIGN_CSS + "\n</head>", 1)
            applied += 1
        else:
            raise SystemExit(f"master_data_redesign: </head> not found in {path}")

    path.write_text(text, encoding="utf-8")
    print(f"Master Data redesign applied to {path}: {applied} update(s)")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: apply_master_data_redesign.py <html_file> [...]")
    for arg in sys.argv[1:]:
        p = Path(arg)
        if p.exists():
            apply_to_file(p)


if __name__ == "__main__":
    main()
