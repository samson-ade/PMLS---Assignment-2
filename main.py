import os
from typing import Optional

import numpy as np
import pandas as pd
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse

app = FastAPI(
    title="Skin Clinic Campaign Analysis API",
    description="API for marketing campaign segmentation and response analysis, optimised for Microsoft Excel Power Query and interactive browser dashboards.",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Load Dataset & Compute Segmentation Tables
# ---------------------------------------------------------------------------
file_dir = os.path.dirname(os.path.abspath(__file__))
data_path = os.path.join(file_dir, "skin clinic campaign.csv")
data = pd.read_csv(data_path)

# Categorise customers based on unique products purchased in the last year
data["Product_Usage"] = pd.cut(
    data["Unique_Products_Purchased"],
    bins=[0, 4, 8, np.inf],
    labels=["1-4", "5-8", ">8"],
)


def calculate_response_rate(
    df: pd.DataFrame, column: str, category_order: Optional[list] = None
) -> pd.DataFrame:
    """Calculate campaign response rates across customer segments."""
    categories = (
        category_order if category_order else list(df[column].dropna().unique())
    )
    results = []

    for category in categories:
        category_data = df[df[column] == category]
        total_customers = len(category_data)
        responders = int((category_data["Response_to_Campaign"] == "Yes").sum())
        non_responders = total_customers - responders
        response_rate = (
            round((responders / total_customers * 100), 2)
            if total_customers > 0
            else 0.0
        )

        results.append(
            {
                "segment": str(category),
                "total_customers": total_customers,
                "responders": responders,
                "non_responders": non_responders,
                "response_rate_pct": response_rate,
            }
        )

    return pd.DataFrame(results)


# Generate tables for each customer segment
gender_table = calculate_response_rate(
    data, "Gender", category_order=["Female", "Male"]
)
age_table = calculate_response_rate(
    data, "AgeGroup", category_order=["<30", "30-50", ">50"]
)
purchase_table = calculate_response_rate(
    data, "Purchase_Last_Quarter", category_order=["Yes", "No"]
)
product_usage_table = calculate_response_rate(
    data, "Product_Usage", category_order=["1-4", "5-8", ">8"]
)

# Generate consolidated summary table
consolidated_list = []
for dim_name, df_dim in [
    ("Gender", gender_table),
    ("Age Group", age_table),
    ("Purchase Last Quarter", purchase_table),
    ("Product Usage", product_usage_table),
]:
    df_copy = df_dim.copy()
    df_copy.insert(0, "dimension", dim_name)
    consolidated_list.append(df_copy)
consolidated_table = pd.concat(consolidated_list, ignore_index=True)

# Overall campaign baseline KPIs
TOTAL_CUSTOMERS = int(len(data))
TOTAL_RESPONDERS = int((data["Response_to_Campaign"] == "Yes").sum())
TOTAL_NON_RESPONDERS = TOTAL_CUSTOMERS - TOTAL_RESPONDERS
OVERALL_RESPONSE_RATE = (
    round((TOTAL_RESPONDERS / TOTAL_CUSTOMERS) * 100, 2) if TOTAL_CUSTOMERS else 0.0
)

TOP_SEGMENT_ROW = consolidated_table.loc[
    consolidated_table["response_rate_pct"].idxmax()
]
LOWEST_SEGMENT_ROW = consolidated_table.loc[
    consolidated_table["response_rate_pct"].idxmin()
]


def get_api_overview() -> dict:
    """Structured JSON API directory returned to programmatic clients and /api-info."""
    return {
        "title": "Skin Clinic Campaign Analysis API",
        "version": "2.0.0",
        "description": "API designed to power Microsoft Excel Power Query and web dashboards.",
        "endpoints": {
            "/campaign-analysis": "Tabular HTML output for Excel Power Query (Get Data -> From Web)",
            "/campaign-analysis?format=json": "JSON formatted campaign analysis data",
            "/api/campaign-analysis": "Direct JSON endpoint with all segmentation tables",
            "/api/filter-segment": "Live multi-dimensional cohort filter endpoint (gender, age_group, purchase_last_quarter, product_usage)",
            "/api-info": "Machine-readable JSON API overview",
            "/health": "Service health check and dataset record count",
            "/docs": "Interactive FastAPI Swagger documentation",
        },
        "excel_instructions": "In Excel, go to Data -> Get Data -> From Web, paste your hosted endpoint URL (/campaign-analysis), select the tables, and click Load.",
    }


def render_dashboard_html() -> str:
    """Interactive visual marketing analytics dashboard rendered directly for browsers at /."""
    top_lift = round(
        float(TOP_SEGMENT_ROW["response_rate_pct"]) - OVERALL_RESPONSE_RATE, 2
    )
    low_lift = round(
        float(LOWEST_SEGMENT_ROW["response_rate_pct"]) - OVERALL_RESPONSE_RATE, 2
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Skin Clinic Campaign Intelligence Dashboard</title>
    <style>
        :root {{
            --slate-900: #0f172a;
            --slate-800: #1e293b;
            --teal-900: #134e4a;
            --teal-700: #0f766e;
            --teal-600: #0d9488;
            --teal-50: #f0fdfa;
            --bg: #f1f5f9;
            --card: #ffffff;
            --border: #e2e8f0;
            --text: #0f172a;
            --text-muted: #64748b;
            --success: #15803d;
            --success-bg: #dcfce7;
            --warning: #b45309;
            --warning-bg: #fef3c7;
            --danger: #b91c1c;
            --danger-bg: #fee2e2;
            --radius: 14px;
            --shadow: 0 4px 20px rgba(15, 23, 42, 0.06);
        }}
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            background: var(--bg);
            color: var(--text);
            line-height: 1.5;
            min-height: 100vh;
        }}
        .topbar {{
            background: linear-gradient(135deg, #0f172a 0%, #134e4a 60%, #0d9488 100%);
            color: #ffffff;
            padding: 28px 20px 66px;
        }}
        .topbar-inner {{
            max-width: 1140px;
            margin: 0 auto;
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            justify-content: space-between;
            gap: 18px;
        }}
        .status-pill {{
            display: inline-flex;
            align-items: center;
            gap: 8px;
            padding: 5px 12px;
            border-radius: 999px;
            background: rgba(255, 255, 255, 0.13);
            border: 1px solid rgba(255, 255, 255, 0.22);
            font-size: 12px;
            font-weight: 600;
            margin-bottom: 10px;
        }}
        .status-dot {{
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: #34d399;
            box-shadow: 0 0 0 3px rgba(52, 211, 153, 0.28);
        }}
        .brand h1 {{
            font-size: 26px;
            font-weight: 700;
            letter-spacing: -0.02em;
            margin-bottom: 6px;
        }}
        .brand p {{
            color: #cbd5e1;
            font-size: 14px;
        }}
        .top-actions {{
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
        }}
        .action-link {{
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 9px 14px;
            border-radius: 9px;
            text-decoration: none;
            font-size: 13px;
            font-weight: 600;
            color: #ffffff;
            background: rgba(255, 255, 255, 0.12);
            border: 1px solid rgba(255, 255, 255, 0.24);
            transition: background 0.15s ease, transform 0.15s ease;
        }}
        .action-link:hover {{
            background: rgba(255, 255, 255, 0.22);
            transform: translateY(-1px);
        }}
        .action-link.primary-btn {{
            background: #ffffff;
            color: var(--teal-900);
            border-color: #ffffff;
        }}
        .action-link.primary-btn:hover {{
            background: var(--teal-50);
        }}
        .main-wrap {{
            max-width: 1140px;
            margin: -44px auto 48px;
            padding: 0 20px;
        }}
        .kpi-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 16px;
            margin-bottom: 22px;
        }}
        .kpi-card {{
            background: var(--card);
            border: 1px solid var(--border);
            border-radius: var(--radius);
            padding: 18px 20px;
            box-shadow: var(--shadow);
        }}
        .kpi-label {{
            font-size: 12px;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            color: var(--text-muted);
            margin-bottom: 6px;
        }}
        .kpi-value {{
            font-size: 24px;
            font-weight: 700;
            color: var(--slate-900);
        }}
        .kpi-sub {{
            font-size: 12px;
            color: var(--text-muted);
            margin-top: 4px;
        }}
        .tabs-bar {{
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            background: var(--card);
            border: 1px solid var(--border);
            border-radius: var(--radius);
            padding: 8px;
            margin-bottom: 22px;
            box-shadow: var(--shadow);
        }}
        .tab-btn {{
            flex: 1 1 200px;
            border: none;
            background: transparent;
            color: var(--text-muted);
            font-size: 14px;
            font-weight: 600;
            padding: 11px 16px;
            border-radius: 10px;
            cursor: pointer;
            transition: all 0.15s ease;
        }}
        .tab-btn:hover {{
            background: #f8fafc;
            color: var(--slate-900);
        }}
        .tab-btn.active {{
            background: var(--teal-700);
            color: #ffffff;
            box-shadow: 0 2px 8px rgba(15, 118, 110, 0.25);
        }}
        .tab-panel {{ display: none; }}
        .tab-panel.active {{ display: block; }}
        .card {{
            background: var(--card);
            border: 1px solid var(--border);
            border-radius: var(--radius);
            padding: 24px;
            box-shadow: var(--shadow);
            margin-bottom: 20px;
        }}
        .card-title {{
            font-size: 17px;
            font-weight: 700;
            color: var(--slate-900);
            margin-bottom: 6px;
        }}
        .card-subtitle {{
            font-size: 13px;
            color: var(--text-muted);
            margin-bottom: 18px;
        }}
        .charts-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
            gap: 18px;
            margin-bottom: 20px;
        }}
        .bar-item {{ margin-bottom: 15px; }}
        .bar-item:last-child {{ margin-bottom: 0; }}
        .bar-head {{
            display: flex;
            justify-content: space-between;
            align-items: baseline;
            font-size: 13px;
            margin-bottom: 6px;
            gap: 8px;
        }}
        .bar-meta {{
            font-size: 12px;
            color: var(--text-muted);
        }}
        .bar-track {{
            width: 100%;
            height: 11px;
            background: #e2e8f0;
            border-radius: 999px;
            overflow: hidden;
        }}
        .bar-fill {{
            height: 100%;
            border-radius: 999px;
            transition: width 0.45s ease;
        }}
        .explorer-layout {{
            display: grid;
            grid-template-columns: 1.15fr 0.95fr;
            gap: 22px;
            align-items: start;
        }}
        @media (max-width: 860px) {{
            .explorer-layout {{ grid-template-columns: 1fr; }}
        }}
        .presets-row {{
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            margin-bottom: 16px;
        }}
        .preset-btn {{
            border: 1px solid var(--border);
            background: #f8fafc;
            color: var(--slate-800);
            padding: 7px 12px;
            border-radius: 8px;
            font-size: 12px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.15s ease;
        }}
        .preset-btn:hover {{
            border-color: var(--teal-600);
            background: var(--teal-50);
            color: var(--teal-900);
        }}
        .filter-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
            gap: 14px;
            margin-bottom: 18px;
        }}
        .form-group label {{
            display: block;
            font-size: 12px;
            font-weight: 600;
            color: #334155;
            margin-bottom: 6px;
        }}
        .form-group select {{
            width: 100%;
            padding: 10px 12px;
            border: 1px solid #cbd5e1;
            border-radius: 9px;
            font-size: 14px;
            background: #ffffff;
            color: var(--text);
            outline: none;
        }}
        .form-group select:focus {{
            border-color: var(--teal-600);
            box-shadow: 0 0 0 3px rgba(13, 148, 136, 0.15);
        }}
        .gauge-wrap {{
            display: flex;
            flex-direction: column;
            align-items: center;
            padding: 6px 0 12px;
        }}
        .gauge-svg {{ width: 220px; height: 124px; }}
        .prob-number {{
            font-size: 34px;
            font-weight: 800;
            margin-top: -16px;
            letter-spacing: -0.02em;
        }}
        .badge {{
            display: inline-flex;
            align-items: center;
            padding: 4px 10px;
            border-radius: 999px;
            font-size: 12px;
            font-weight: 700;
        }}
        .badge-success {{ background: var(--success-bg); color: var(--success); }}
        .badge-warning {{ background: var(--warning-bg); color: var(--warning); }}
        .badge-danger {{ background: var(--danger-bg); color: var(--danger); }}
        .badge-teal {{ background: #ccfbf1; color: #115e59; }}
        .badge-neutral {{ background: #e2e8f0; color: #334155; }}
        .decision-banner {{
            margin: 12px 0;
            padding: 12px 14px;
            border-radius: 10px;
            font-size: 13px;
            font-weight: 600;
            text-align: center;
            border: 1px solid transparent;
        }}
        .metric-row {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 8px 0;
            border-bottom: 1px solid var(--border);
            font-size: 13px;
        }}
        .metric-row:last-child {{ border-bottom: none; }}
        .metric-row span {{ color: var(--text-muted); }}

        .sub-filter-bar {{
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            gap: 10px;
            margin-bottom: 16px;
        }}
        .pill-group {{
            display: flex;
            flex-wrap: wrap;
            gap: 6px;
        }}
        .pill-btn {{
            border: 1px solid var(--border);
            background: #f8fafc;
            color: #475569;
            padding: 6px 12px;
            border-radius: 999px;
            font-size: 12px;
            font-weight: 600;
            cursor: pointer;
        }}
        .pill-btn.active {{
            background: var(--teal-700);
            color: #ffffff;
            border-color: var(--teal-700);
        }}
        .export-btn {{
            border: 1px solid var(--teal-700);
            background: var(--teal-50);
            color: var(--teal-900);
            padding: 7px 14px;
            border-radius: 8px;
            font-size: 12px;
            font-weight: 700;
            cursor: pointer;
        }}
        .export-btn:hover {{ background: #ccfbf1; }}
        .table-wrap {{ overflow-x: auto; }}
        table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 13px;
        }}
        th {{
            text-align: left;
            padding: 11px 12px;
            background: #f8fafc;
            color: #475569;
            font-size: 12px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.03em;
            border-bottom: 1px solid var(--border);
            white-space: nowrap;
        }}
        td {{
            padding: 11px 12px;
            border-bottom: 1px solid var(--border);
            vertical-align: middle;
        }}
        tr:hover td {{ background: #f8fafc; }}
        .mini-bar-bg {{
            width: 90px;
            height: 7px;
            background: #e2e8f0;
            border-radius: 999px;
            overflow: hidden;
            display: inline-block;
            vertical-align: middle;
            margin-right: 8px;
        }}
        .mini-bar-fill {{ height: 100%; border-radius: 999px; }}
        .pq-box {{
            background: #f0fdfa;
            border: 1px solid #99f6e4;
            border-radius: 12px;
            padding: 18px;
            margin-bottom: 18px;
        }}
        .url-bar {{
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
            margin-top: 10px;
            align-items: center;
        }}
        .url-input {{
            flex: 1 1 260px;
            padding: 10px 12px;
            border-radius: 8px;
            border: 1px solid #99f6e4;
            background: #ffffff;
            font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
            font-size: 13px;
            color: var(--slate-900);
        }}
        .copy-btn {{
            border: none;
            background: var(--teal-700);
            color: #ffffff;
            padding: 10px 16px;
            border-radius: 8px;
            font-size: 13px;
            font-weight: 600;
            cursor: pointer;
        }}
        .copy-btn:hover {{ background: var(--teal-900); }}
        pre.code-block {{
            margin-top: 10px;
            background: #0f172a;
            color: #e2e8f0;
            padding: 14px;
            border-radius: 10px;
            overflow-x: auto;
            font-size: 12px;
            line-height: 1.5;
        }}
        footer {{
            text-align: center;
            color: var(--text-muted);
            font-size: 12px;
            padding: 8px 16px 28px;
        }}
    </style>
</head>
<body>
    <header class="topbar">
        <div class="topbar-inner">
            <div class="brand">
                <div class="status-pill">
                    <span class="status-dot"></span>
                    <span>API Online &bull; {TOTAL_CUSTOMERS:,} Customer Records Loaded</span>
                </div>
                <h1>Skin Clinic Campaign Intelligence Dashboard</h1>
                <p>Marketing Segmentation &amp; Conversion Analytics &bull; Powered by FastAPI &amp; Excel Power Query</p>
            </div>
            <div class="top-actions">
                <a class="action-link primary-btn" href="/campaign-analysis">Excel Power Query Tables</a>
                <a class="action-link" href="/docs" target="_blank" rel="noopener">Swagger UI (/docs)</a>
                <a class="action-link" href="/api/campaign-analysis" target="_blank" rel="noopener">JSON Data</a>
                <a class="action-link" href="/api-info" target="_blank" rel="noopener">API Info</a>
            </div>
        </div>
    </header>

    <main class="main-wrap">
        <section class="kpi-grid">
            <div class="kpi-card">
                <div class="kpi-label">Targeted Audience</div>
                <div class="kpi-value">{TOTAL_CUSTOMERS:,}</div>
                <div class="kpi-sub">Total customers in campaign cohort</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Overall Response Rate</div>
                <div class="kpi-value">{OVERALL_RESPONSE_RATE:.2f}%</div>
                <div class="kpi-sub">{TOTAL_RESPONDERS:,} Responders &bull; {TOTAL_NON_RESPONDERS:,} Non-Responders</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Top Performing Segment</div>
                <div class="kpi-value" style="color: var(--success);">{TOP_SEGMENT_ROW['response_rate_pct']:.2f}%</div>
                <div class="kpi-sub">{TOP_SEGMENT_ROW['dimension']}: <strong>{TOP_SEGMENT_ROW['segment']}</strong> (+{top_lift:.2f} pp vs. avg)</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Largest Conversion Gap</div>
                <div class="kpi-value" style="color: var(--danger);">{LOWEST_SEGMENT_ROW['response_rate_pct']:.2f}%</div>
                <div class="kpi-sub">{LOWEST_SEGMENT_ROW['dimension']}: <strong>{LOWEST_SEGMENT_ROW['segment']}</strong> ({low_lift:.2f} pp vs. avg)</div>
            </div>
        </section>

        <nav class="tabs-bar" role="tablist">
            <button class="tab-btn active" data-tab="visuals" role="tab">Visual Segmentation &amp; Explorer</button>
            <button class="tab-btn" data-tab="tables" role="tab">Segmentation Tables &amp; Export</button>
            <button class="tab-btn" data-tab="excel" role="tab">Excel Power Query &amp; REST API</button>
        </nav>

        <!-- TAB 1: VISUAL CHARTS + INTERACTIVE COHORT EXPLORER -->
        <section id="tab-visuals" class="tab-panel active">
            <div class="charts-grid" id="segmentChartsGrid">
                <div class="card">Loading segmentation charts...</div>
            </div>

            <div class="card">
                <div class="card-title">Interactive Multi-Segment Cohort Explorer</div>
                <div class="card-subtitle">Combine customer demographics and purchase history to compute exact campaign conversion rates live via <code>GET /api/filter-segment</code>.</div>

                <div class="explorer-layout">
                    <div>
                        <div class="presets-row">
                            <button type="button" class="preset-btn" onclick="applyPreset('vip')">VIP High-Value Cohort</button>
                            <button type="button" class="preset-btn" onclick="applyPreset('active')">Active Recent Buyers</button>
                            <button type="button" class="preset-btn" onclick="applyPreset('dormant')">Dormant Re-engagement</button>
                            <button type="button" class="preset-btn" onclick="applyPreset('all')">Reset (All 10,000)</button>
                        </div>

                        <div class="filter-grid">
                            <div class="form-group">
                                <label for="fGender">Gender</label>
                                <select id="fGender" onchange="runCohortFilter()">
                                    <option value="All">All Genders</option>
                                    <option value="Female">Female</option>
                                    <option value="Male">Male</option>
                                </select>
                            </div>
                            <div class="form-group">
                                <label for="fAge">Age Group</label>
                                <select id="fAge" onchange="runCohortFilter()">
                                    <option value="All">All Age Groups</option>
                                    <option value="<30">&lt;30</option>
                                    <option value="30-50">30-50</option>
                                    <option value=">50">&gt;50</option>
                                </select>
                            </div>
                            <div class="form-group">
                                <label for="fPurchase">Purchased Last Quarter</label>
                                <select id="fPurchase" onchange="runCohortFilter()">
                                    <option value="All">All Recency</option>
                                    <option value="Yes">Yes (Active)</option>
                                    <option value="No">No (Inactive)</option>
                                </select>
                            </div>
                            <div class="form-group">
                                <label for="fUsage">Unique Products Purchased</label>
                                <select id="fUsage" onchange="runCohortFilter()">
                                    <option value="All">All Usage Tiers</option>
                                    <option value="1-4">1-4 Products</option>
                                    <option value="5-8">5-8 Products</option>
                                    <option value=">8">&gt;8 Products</option>
                                </select>
                            </div>
                        </div>

                        <div style="background:#f8fafc; border:1px solid var(--border); border-radius:10px; padding:14px; font-size:13px; color:#334155;">
                            <strong>Strategic Insight:</strong> Combining <strong>Female</strong>, aged <strong>30-50</strong>, with an active purchase in the last quarter and <strong>&gt;8 unique products</strong> isolates the highest-converting audience for priority campaign budget allocation.
                        </div>
                    </div>

                    <div style="background:#f8fafc; border:1px solid var(--border); border-radius:12px; padding:20px;">
                        <div class="gauge-wrap">
                            <svg class="gauge-svg" viewBox="0 0 220 120" aria-label="Cohort Response Rate Gauge">
                                <path d="M 20 105 A 90 90 0 0 1 200 105" fill="none" stroke="#e2e8f0" stroke-width="18" stroke-linecap="round" />
                                <path id="cohortGaugeArc" d="M 20 105 A 90 90 0 0 1 200 105" fill="none" stroke="#0f766e" stroke-width="18" stroke-linecap="round" stroke-dasharray="282.74" stroke-dashoffset="282.74" style="transition: stroke-dashoffset 0.45s ease, stroke 0.3s ease;" />
                            </svg>
                            <div id="cohortRateDisplay" class="prob-number">--%</div>
                            <div style="margin-top:8px;">
                                <span id="cohortTierBadge" class="badge badge-neutral">Loading...</span>
                            </div>
                        </div>

                        <div id="cohortActionBanner" class="decision-banner" style="background:#ffffff; color:#334155;">
                            Evaluating cohort...
                        </div>

                        <div>
                            <div class="metric-row">
                                <span>Matching Customers</span>
                                <strong id="cohortCount">--</strong>
                            </div>
                            <div class="metric-row">
                                <span>Responders / Non-Responders</span>
                                <strong id="cohortSplit">--</strong>
                            </div>
                            <div class="metric-row">
                                <span>Lift vs. Campaign Average ({OVERALL_RESPONSE_RATE:.2f}%)</span>
                                <strong id="cohortLift">--</strong>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </section>

        <!-- TAB 2: SEGMENTATION TABLES -->
        <section id="tab-tables" class="tab-panel">
            <div class="card">
                <div class="card-title">Campaign Segmentation Summary Tables</div>
                <div class="card-subtitle">Live data served from <code>GET /api/campaign-analysis</code>. Use the filter pills or export directly to CSV.</div>

                <div class="sub-filter-bar">
                    <div class="pill-group" id="dimPills">
                        <button class="pill-btn active" data-dim="All">All Dimensions</button>
                        <button class="pill-btn" data-dim="Gender">Gender</button>
                        <button class="pill-btn" data-dim="Age Group">Age Group</button>
                        <button class="pill-btn" data-dim="Purchase Last Quarter">Purchase Last Quarter</button>
                        <button class="pill-btn" data-dim="Product Usage">Product Usage</button>
                    </div>
                    <button type="button" class="export-btn" onclick="downloadCsv()">Download CSV</button>
                </div>

                <div class="table-wrap">
                    <table>
                        <thead>
                            <tr>
                                <th>Dimension</th>
                                <th>Segment</th>
                                <th>Total Customers</th>
                                <th>Responders</th>
                                <th>Non-Responders</th>
                                <th>Response Rate</th>
                                <th>Lift vs. Avg</th>
                            </tr>
                        </thead>
                        <tbody id="summaryTableBody">
                            <tr><td colspan="7" style="text-align:center; color:#64748b;">Loading segmentation tables...</td></tr>
                        </tbody>
                    </table>
                </div>
            </div>
        </section>

        <!-- TAB 3: EXCEL POWER QUERY & REST API -->
        <section id="tab-excel" class="tab-panel">
            <div class="card">
                <div class="card-title">Microsoft Excel Power Query Quick Connect</div>
                <div class="card-subtitle">Connect Microsoft Excel directly to the live semantic HTML tables served at <code>/campaign-analysis</code>.</div>

                <div class="pq-box">
                    <div style="font-size:13px; font-weight:700; color:#115e59;">Live Power Query Endpoint URL</div>
                    <div class="url-bar">
                        <input type="text" id="pqUrlInput" class="url-input" readonly />
                        <button type="button" class="copy-btn" onclick="copyText('pqUrlInput', this)">Copy URL</button>
                        <a class="action-link" href="/campaign-analysis" style="background:#0f172a; border-color:#0f172a;">Open Tables Page</a>
                    </div>
                    <ol style="margin-top:14px; margin-left:18px; font-size:13px; color:#134e4a; line-height:1.7;">
                        <li>Open Microsoft Excel and go to <strong>Data &rarr; Get Data &rarr; From Other Sources &rarr; From Web</strong>.</li>
                        <li>Paste the URL above (ending in <code>/campaign-analysis</code>) and click <strong>OK</strong>.</li>
                        <li>In the Navigator panel, select any of the 5 named tables (<em>Gender</em>, <em>Age Group</em>, <em>Purchase Last Quarter</em>, <em>Product Usage</em>, or <em>Consolidated Summary</em>) and click <strong>Load</strong>.</li>
                    </ol>
                </div>

                <div class="card-title" style="margin-top: 20px;">Available API Endpoints</div>
                <div class="card-subtitle">Browser visits to <code>/</code> load this visual dashboard, while programmatic API clients calling <code>/</code> continue receiving JSON.</div>
                <div class="table-wrap">
                    <table>
                        <thead>
                            <tr>
                                <th>Method</th>
                                <th>Endpoint</th>
                                <th>Description</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr><td><span class="badge badge-teal">GET</span></td><td><a href="/campaign-analysis"><code>/campaign-analysis</code></a></td><td>Tabular HTML output for Excel Power Query (<code>Data &rarr; From Web</code>)</td></tr>
                            <tr><td><span class="badge badge-teal">GET</span></td><td><a href="/campaign-analysis?format=json" target="_blank"><code>/campaign-analysis?format=json</code></a></td><td>JSON formatted campaign analysis data</td></tr>
                            <tr><td><span class="badge badge-teal">GET</span></td><td><a href="/api/campaign-analysis" target="_blank"><code>/api/campaign-analysis</code></a></td><td>Direct JSON endpoint with all 5 segmentation tables</td></tr>
                            <tr><td><span class="badge badge-teal">GET</span></td><td><a href="/api/filter-segment?gender=Female&amp;age_group=30-50&amp;purchase_last_quarter=Yes&amp;product_usage=%3E8" target="_blank"><code>/api/filter-segment</code></a></td><td>Dynamic multi-segment cohort slicing and lift analysis</td></tr>
                            <tr><td><span class="badge badge-teal">GET</span></td><td><a href="/api-info" target="_blank"><code>/api-info</code></a></td><td>Machine-readable JSON API directory</td></tr>
                            <tr><td><span class="badge badge-teal">GET</span></td><td><a href="/health" target="_blank"><code>/health</code></a></td><td>Service health check and loaded record count</td></tr>
                            <tr><td><span class="badge badge-teal">GET</span></td><td><a href="/docs" target="_blank"><code>/docs</code></a></td><td>Interactive FastAPI Swagger UI documentation</td></tr>
                        </tbody>
                    </table>
                </div>

                <div style="margin-top: 18px;">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <strong style="font-size:13px;">Quick cURL Example</strong>
                        <button type="button" class="copy-btn" style="padding:6px 12px; font-size:12px;" onclick="copyCurl(this)">Copy cURL</button>
                    </div>
                    <pre class="code-block" id="curlSnippet"></pre>
                </div>
            </div>
        </section>
    </main>

    <footer>
        Skin Clinic Campaign Intelligence API &bull; M10 PMLS Assignment 2 &bull; FastAPI + Excel Power Query &bull; Hosted on Render
    </footer>

    <script>
        const BASELINE = {OVERALL_RESPONSE_RATE};
        let consolidatedRows = [];
        let activeDimension = 'All';

        // Main tab switching
        document.querySelectorAll('.tab-btn').forEach(btn => {{
            btn.addEventListener('click', () => {{
                document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
                document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
                btn.classList.add('active');
                document.getElementById('tab-' + btn.dataset.tab).classList.add('active');
            }});
        }});

        // Dimension filter pills for Tab 2
        document.querySelectorAll('#dimPills .pill-btn').forEach(btn => {{
            btn.addEventListener('click', () => {{
                document.querySelectorAll('#dimPills .pill-btn').forEach(b => b.classList.remove('active'));
                btn.classList.add('active');
                activeDimension = btn.dataset.dim;
                renderSummaryTable();
            }});
        }});

        function rateColor(rate) {{
            if (rate >= 45) return '#0f766e';
            if (rate >= 35) return '#0284c7';
            if (rate >= 25) return '#d97706';
            return '#dc2626';
        }}

        function liftBadge(rate) {{
            const diff = +(rate - BASELINE).toFixed(2);
            const sign = diff >= 0 ? '+' : '';
            const cls = diff >= 0 ? 'badge-success' : 'badge-danger';
            return `<span class="badge ${{cls}}">${{sign}}${{diff.toFixed(2)}} pp</span>`;
        }}

        async function loadCampaignData() {{
            try {{
                const res = await fetch('/api/campaign-analysis');
                const data = await res.json();
                consolidatedRows = data.consolidated_summary || [];

                const sections = [
                    {{ title: '1. Gender vs. Campaign Response', sub: 'Demographic receptivity across customer gender', rows: data.gender_analysis || [] }},
                    {{ title: '2. Age Group vs. Campaign Response', sub: 'Peak responsiveness concentrated in 30–50 cohort', rows: data.age_group_analysis || [] }},
                    {{ title: '3. Purchase Last Quarter vs. Response', sub: 'Recency is the strongest binary conversion signal', rows: data.purchase_last_quarter_analysis || [] }},
                    {{ title: '4. Product Usage vs. Campaign Response', sub: 'Distinct products purchased in the past 12 months', rows: data.product_usage_analysis || [] }}
                ];

                const grid = document.getElementById('segmentChartsGrid');
                grid.innerHTML = sections.map(sec => `
                    <div class="card" style="margin-bottom:0;">
                        <div class="card-title">${{sec.title}}</div>
                        <div class="card-subtitle">${{sec.sub}}</div>
                        ${{sec.rows.map(r => {{
                            const c = rateColor(r.response_rate_pct);
                            return `
                                <div class="bar-item">
                                    <div class="bar-head">
                                        <span><strong>${{r.segment}}</strong> <span class="bar-meta">(${{r.responders.toLocaleString()}} / ${{r.total_customers.toLocaleString()}})</span></span>
                                        <span><strong style="color:${{c}};">${{r.response_rate_pct.toFixed(2)}}%</strong> ${{liftBadge(r.response_rate_pct)}}</span>
                                    </div>
                                    <div class="bar-track">
                                        <div class="bar-fill" style="width:${{Math.min(100, r.response_rate_pct)}}%; background:${{c}};"></div>
                                    </div>
                                </div>
                            `;
                        }}).join('')}}
                    </div>
                `).join('');

                renderSummaryTable();
            }} catch (err) {{
                document.getElementById('segmentChartsGrid').innerHTML = '<div class="card">Failed to load segmentation data.</div>';
            }}
        }}

        function renderSummaryTable() {{
            const rows = activeDimension === 'All'
                ? consolidatedRows
                : consolidatedRows.filter(r => r.dimension === activeDimension);

            const tbody = document.getElementById('summaryTableBody');
            tbody.innerHTML = rows.map(r => {{
                const c = rateColor(r.response_rate_pct);
                return `<tr>
                    <td>${{r.dimension}}</td>
                    <td><strong>${{r.segment}}</strong></td>
                    <td>${{r.total_customers.toLocaleString()}}</td>
                    <td>${{r.responders.toLocaleString()}}</td>
                    <td>${{r.non_responders.toLocaleString()}}</td>
                    <td style="white-space:nowrap;">
                        <span class="mini-bar-bg"><span class="mini-bar-fill" style="width:${{Math.min(100, r.response_rate_pct)}}%; background:${{c}};"></span></span>
                        <strong style="color:${{c}};">${{r.response_rate_pct.toFixed(2)}}%</strong>
                    </td>
                    <td>${{liftBadge(r.response_rate_pct)}}</td>
                </tr>`;
            }}).join('');
        }}

        function applyPreset(name) {{
            const map = {{
                vip:     {{ g: 'Female', a: '30-50', p: 'Yes', u: '>8' }},
                active:  {{ g: 'All',    a: 'All',   p: 'Yes', u: 'All' }},
                dormant: {{ g: 'All',    a: 'All',   p: 'No',  u: '1-4' }},
                all:     {{ g: 'All',    a: 'All',   p: 'All', u: 'All' }}
            }};
            const cfg = map[name];
            if (!cfg) return;
            document.getElementById('fGender').value = cfg.g;
            document.getElementById('fAge').value = cfg.a;
            document.getElementById('fPurchase').value = cfg.p;
            document.getElementById('fUsage').value = cfg.u;
            runCohortFilter();
        }}

        async function runCohortFilter() {{
            const params = new URLSearchParams();
            const g = document.getElementById('fGender').value;
            const a = document.getElementById('fAge').value;
            const p = document.getElementById('fPurchase').value;
            const u = document.getElementById('fUsage').value;
            if (g !== 'All') params.set('gender', g);
            if (a !== 'All') params.set('age_group', a);
            if (p !== 'All') params.set('purchase_last_quarter', p);
            if (u !== 'All') params.set('product_usage', u);

            try {{
                const res = await fetch('/api/filter-segment?' + params.toString());
                const d = await res.json();
                const rate = Number(d.response_rate_pct || 0);
                const arcLength = 282.74;
                const offset = arcLength * (1 - Math.min(1, Math.max(0, rate / 100)));

                let color = '#15803d', badgeCls = 'badge badge-success', bg = '#f0fdf4', border = '#bbf7d0';
                if (rate < 25) {{
                    color = '#b91c1c'; badgeCls = 'badge badge-danger'; bg = '#fef2f2'; border = '#fecaca';
                }} else if (rate < 45) {{
                    color = '#b45309'; badgeCls = 'badge badge-warning'; bg = '#fffbeb'; border = '#fde68a';
                }}

                const arc = document.getElementById('cohortGaugeArc');
                arc.style.strokeDashoffset = offset.toFixed(2);
                arc.style.stroke = color;

                const rateEl = document.getElementById('cohortRateDisplay');
                rateEl.innerText = rate.toFixed(2) + '%';
                rateEl.style.color = color;

                const badge = document.getElementById('cohortTierBadge');
                badge.className = badgeCls;
                badge.innerText = d.targeting_tier;

                const banner = document.getElementById('cohortActionBanner');
                banner.style.background = bg;
                banner.style.borderColor = border;
                banner.style.color = color;
                banner.innerText = d.recommended_action;

                document.getElementById('cohortCount').innerText = `${{d.matching_customers.toLocaleString()}} (${{d.share_of_total_pct.toFixed(2)}}% of cohort)`;
                document.getElementById('cohortSplit').innerText = `${{d.responders.toLocaleString()}} Yes / ${{d.non_responders.toLocaleString()}} No`;
                const sign = d.lift_vs_baseline_pp >= 0 ? '+' : '';
                document.getElementById('cohortLift').innerText = `${{sign}}${{d.lift_vs_baseline_pp.toFixed(2)}} pp`;
            }} catch (err) {{
                document.getElementById('cohortActionBanner').innerText = 'Unable to filter cohort: ' + err.message;
            }}
        }}

        function downloadCsv() {{
            const rows = activeDimension === 'All'
                ? consolidatedRows
                : consolidatedRows.filter(r => r.dimension === activeDimension);
            const header = ['dimension', 'segment', 'total_customers', 'responders', 'non_responders', 'response_rate_pct'];
            const lines = [header.join(',')].concat(
                rows.map(r => header.map(k => `"${{String(r[k]).replace(/"/g, '""')}}"`).join(','))
            );
            const blob = new Blob([lines.join('\\n')], {{ type: 'text/csv;charset=utf-8;' }});
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'skin_clinic_campaign_analysis.csv';
            a.click();
            URL.revokeObjectURL(url);
        }}

        function initEndpoints() {{
            const origin = window.location.origin;
            document.getElementById('pqUrlInput').value = origin + '/campaign-analysis';
            document.getElementById('curlSnippet').innerText =
`# Fetch all segmentation tables as JSON
curl -s "${{origin}}/api/campaign-analysis"

# Filter VIP cohort (Female, 30-50, Active Last Quarter, >8 Products)
curl -s "${{origin}}/api/filter-segment?gender=Female&age_group=30-50&purchase_last_quarter=Yes&product_usage=%3E8"`;
        }}

        function copyText(inputId, btn) {{
            const el = document.getElementById(inputId);
            navigator.clipboard.writeText(el.value);
            const orig = btn.innerText;
            btn.innerText = 'Copied!';
            setTimeout(() => btn.innerText = orig, 1500);
        }}

        function copyCurl(btn) {{
            navigator.clipboard.writeText(document.getElementById('curlSnippet').innerText);
            const orig = btn.innerText;
            btn.innerText = 'Copied!';
            setTimeout(() => btn.innerText = orig, 1500);
        }}

        initEndpoints();
        loadCampaignData();
        applyPreset('vip');
    </script>
</body>
</html>
"""


# ---------------------------------------------------------------------------
# API Endpoints
# ---------------------------------------------------------------------------
@app.get("/", summary="Visual Campaign Dashboard (Browsers) / API Overview (JSON Clients)")
def home(request: Request):
    """
    Serves the interactive visual Skin Clinic Campaign Intelligence Dashboard to browsers,
    while preserving the structured JSON API overview for programmatic clients.
    """
    accept = request.headers.get("accept", "")
    if "text/html" in accept.lower():
        return HTMLResponse(content=render_dashboard_html())
    return JSONResponse(content=get_api_overview())


@app.get("/api-info", summary="API Overview (JSON)")
def api_info():
    """Always returns the machine-readable JSON overview of the API."""
    return get_api_overview()


@app.get("/health", summary="Health Check")
def health_check():
    return {"status": "healthy", "total_records_loaded": TOTAL_CUSTOMERS}


@app.get("/api/campaign-analysis", summary="All Segmentation Tables (JSON)")
def get_campaign_analysis_json():
    return {
        "gender_analysis": gender_table.to_dict(orient="records"),
        "age_group_analysis": age_table.to_dict(orient="records"),
        "purchase_last_quarter_analysis": purchase_table.to_dict(orient="records"),
        "product_usage_analysis": product_usage_table.to_dict(orient="records"),
        "consolidated_summary": consolidated_table.to_dict(orient="records"),
    }


@app.get("/api/filter-segment", summary="Interactive Multi-Segment Cohort Filter")
def filter_segment(
    gender: Optional[str] = None,
    age_group: Optional[str] = None,
    purchase_last_quarter: Optional[str] = None,
    product_usage: Optional[str] = None,
):
    """Computes live campaign response metrics for any combination of customer segment filters."""
    filtered = data
    if gender:
        filtered = filtered[filtered["Gender"] == gender]
    if age_group:
        filtered = filtered[filtered["AgeGroup"] == age_group]
    if purchase_last_quarter:
        filtered = filtered[filtered["Purchase_Last_Quarter"] == purchase_last_quarter]
    if product_usage:
        filtered = filtered[filtered["Product_Usage"].astype(str) == product_usage]

    matching = int(len(filtered))
    responders = int((filtered["Response_to_Campaign"] == "Yes").sum()) if matching else 0
    non_responders = matching - responders
    rate = round((responders / matching) * 100, 2) if matching else 0.0
    share_pct = round((matching / TOTAL_CUSTOMERS) * 100, 2) if TOTAL_CUSTOMERS else 0.0
    lift_pp = round(rate - OVERALL_RESPONSE_RATE, 2) if matching else 0.0

    if matching == 0:
        tier = "No Matching Customers"
        action = "Broaden filter criteria to evaluate an active customer segment."
    elif rate >= 50.0:
        tier = "Tier 1: Priority High-Conversion"
        action = "Allocate priority direct marketing budget & personalised premium offers."
    elif rate >= 35.0:
        tier = "Tier 2: Core Growth Opportunity"
        action = "Include in targeted digital campaigns & cross-product bundle promotions."
    else:
        tier = "Tier 3: Nurture / Re-engagement"
        action = "Use low-cost automated nurture workflows and introductory sampling offers."

    return {
        "filters": {
            "gender": gender or "All",
            "age_group": age_group or "All",
            "purchase_last_quarter": purchase_last_quarter or "All",
            "product_usage": product_usage or "All",
        },
        "matching_customers": matching,
        "share_of_total_pct": share_pct,
        "responders": responders,
        "non_responders": non_responders,
        "response_rate_pct": rate,
        "overall_baseline_pct": OVERALL_RESPONSE_RATE,
        "lift_vs_baseline_pp": lift_pp,
        "targeting_tier": tier,
        "recommended_action": action,
    }


@app.get("/campaign-analysis", response_class=HTMLResponse, summary="Tabular HTML for Excel Power Query")
def get_campaign_analysis(request: Request, format: Optional[str] = None):
    # Support JSON requests via query param or Accept header
    accept_header = request.headers.get("accept", "")
    if format == "json" or (
        "application/json" in accept_header and "text/html" not in accept_header
    ):
        return JSONResponse(content=get_campaign_analysis_json())

    # Build clean semantic HTML tables for Excel Power Query
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Skin Clinic Campaign Analysis</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            background-color: #f8fafc;
            color: #1e293b;
            margin: 0;
            padding: 40px 20px;
        }}
        .container {{
            max-width: 1000px;
            margin: 0 auto;
            background: #ffffff;
            padding: 36px;
            border-radius: 12px;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -2px rgba(0, 0, 0, 0.1);
        }}
        .top-nav {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 16px;
            flex-wrap: wrap;
            gap: 10px;
        }}
        .back-link {{
            text-decoration: none;
            color: #0f766e;
            font-weight: 600;
            font-size: 14px;
        }}
        .back-link:hover {{ text-decoration: underline; }}
        h1 {{
            color: #0f172a;
            margin-top: 0;
            font-size: 26px;
            border-bottom: 2px solid #e2e8f0;
            padding-bottom: 12px;
        }}
        .subtitle {{
            color: #64748b;
            font-size: 15px;
            margin-bottom: 25px;
        }}
        .notice {{
            background: #ecfdf5;
            border-left: 4px solid #10b981;
            padding: 14px 18px;
            border-radius: 6px;
            margin-bottom: 30px;
            font-size: 14px;
            color: #065f46;
        }}
        h2 {{
            color: #0f766e;
            font-size: 19px;
            margin-top: 32px;
            margin-bottom: 12px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-bottom: 28px;
            font-size: 14px;
        }}
        caption {{
            caption-side: top;
            text-align: left;
            font-weight: 600;
            color: #475569;
            margin-bottom: 8px;
            font-size: 13px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        th, td {{
            padding: 12px 16px;
            text-align: left;
            border-bottom: 1px solid #e2e8f0;
        }}
        th {{
            background-color: #f1f5f9;
            color: #334155;
            font-weight: 600;
            border-top: 1px solid #cbd5e1;
            border-bottom: 2px solid #cbd5e1;
        }}
        tr:hover {{
            background-color: #f8fafc;
        }}
        .badge {{
            display: inline-block;
            padding: 3px 8px;
            border-radius: 9999px;
            font-size: 12px;
            font-weight: 600;
            background: #ccfbf1;
            color: #115e59;
        }}
        footer {{
            margin-top: 40px;
            padding-top: 15px;
            border-top: 1px solid #e2e8f0;
            font-size: 12px;
            color: #94a3b8;
            text-align: center;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="top-nav">
            <a class="back-link" href="/">&larr; Back to Interactive Visual Dashboard</a>
            <a class="back-link" href="/docs">Swagger API Docs &rarr;</a>
        </div>
        <h1>Skin Clinic Marketing Campaign Analysis</h1>
        <p class="subtitle">API Endpoint serving customer segmentation &amp; response performance for Excel Power Query</p>

        <div class="notice">
            <strong>Power Query Quick Connect:</strong> In Excel, navigate to <em>Data &rarr; Get Data &rarr; From Web</em>, paste this endpoint URL, and select the desired tables from the navigator to import directly into your spreadsheet.
        </div>

        <h2>1. Gender vs Campaign Response</h2>
        <table id="gender_table">
            <caption>Gender Segment Response Analysis</caption>
            <thead>
                <tr>
                    <th>Segment</th>
                    <th>Total Customers</th>
                    <th>Responders</th>
                    <th>Non-Responders</th>
                    <th>Response Rate (%)</th>
                </tr>
            </thead>
            <tbody>
                {"".join(f"<tr><td><strong>{row['segment']}</strong></td><td>{row['total_customers']:,}</td><td>{row['responders']:,}</td><td>{row['non_responders']:,}</td><td><span class='badge'>{row['response_rate_pct']}%</span></td></tr>" for _, row in gender_table.iterrows())}
            </tbody>
        </table>

        <h2>2. Age Group vs Campaign Response</h2>
        <table id="age_table">
            <caption>Age Group Segment Response Analysis</caption>
            <thead>
                <tr>
                    <th>Segment</th>
                    <th>Total Customers</th>
                    <th>Responders</th>
                    <th>Non-Responders</th>
                    <th>Response Rate (%)</th>
                </tr>
            </thead>
            <tbody>
                {"".join(f"<tr><td><strong>{row['segment']}</strong></td><td>{row['total_customers']:,}</td><td>{row['responders']:,}</td><td>{row['non_responders']:,}</td><td><span class='badge'>{row['response_rate_pct']}%</span></td></tr>" for _, row in age_table.iterrows())}
            </tbody>
        </table>

        <h2>3. Purchase in Last Quarter vs Campaign Response</h2>
        <table id="purchase_table">
            <caption>Purchase In Last Quarter Response Analysis</caption>
            <thead>
                <tr>
                    <th>Segment</th>
                    <th>Total Customers</th>
                    <th>Responders</th>
                    <th>Non-Responders</th>
                    <th>Response Rate (%)</th>
                </tr>
            </thead>
            <tbody>
                {"".join(f"<tr><td><strong>{row['segment']}</strong></td><td>{row['total_customers']:,}</td><td>{row['responders']:,}</td><td>{row['non_responders']:,}</td><td><span class='badge'>{row['response_rate_pct']}%</span></td></tr>" for _, row in purchase_table.iterrows())}
            </tbody>
        </table>

        <h2>4. Product Usage vs Campaign Response</h2>
        <table id="product_usage_table">
            <caption>Product Usage Segment Response Analysis</caption>
            <thead>
                <tr>
                    <th>Segment</th>
                    <th>Total Customers</th>
                    <th>Responders</th>
                    <th>Non-Responders</th>
                    <th>Response Rate (%)</th>
                </tr>
            </thead>
            <tbody>
                {"".join(f"<tr><td><strong>{row['segment']}</strong></td><td>{row['total_customers']:,}</td><td>{row['responders']:,}</td><td>{row['non_responders']:,}</td><td><span class='badge'>{row['response_rate_pct']}%</span></td></tr>" for _, row in product_usage_table.iterrows())}
            </tbody>
        </table>

        <h2>5. Consolidated Summary (All Segments)</h2>
        <table id="consolidated_table">
            <caption>Consolidated Campaign Analysis Table</caption>
            <thead>
                <tr>
                    <th>Dimension</th>
                    <th>Segment</th>
                    <th>Total Customers</th>
                    <th>Responders</th>
                    <th>Non-Responders</th>
                    <th>Response Rate (%)</th>
                </tr>
            </thead>
            <tbody>
                {"".join(f"<tr><td>{row['dimension']}</td><td><strong>{row['segment']}</strong></td><td>{row['total_customers']:,}</td><td>{row['responders']:,}</td><td>{row['non_responders']:,}</td><td><span class='badge'>{row['response_rate_pct']}%</span></td></tr>" for _, row in consolidated_table.iterrows())}
            </tbody>
        </table>

        <footer>
            Skin Clinic Campaign Intelligence API &bull; M10 PMLS Assignment 2 &bull; Developed for Excel Power Query
        </footer>
    </div>
</body>
</html>
"""
    return html_content
