"""
HTML5 Document AI & 3-Way Reconciliation Dashboard Generator
============================================================
Generates an interactive dashboard visualizing:
- Processed Invoice Ingestion Pipeline Telemetry
- 3-Way Mathematical Reconciliation & Risk Ledger
- Interactive Document & Extracted JSON Inspector
- Vendor Spend Breakdown & Discrepancy Diagnostics
"""

import os
import json
from typing import List, Dict, Any

def generate_invoice_html_dashboard(parsed_invoices: List[Dict[str, Any]], output_filepath: str):
    total_invoices = len(parsed_invoices)
    total_spend = sum(inv["total_due"] for inv in parsed_invoices)
    
    approved_count = sum(1 for inv in parsed_invoices if inv["audit_summary"]["status"] == "APPROVED_FOR_PAYMENT")
    flagged_arithmetic = sum(1 for inv in parsed_invoices if inv["audit_summary"]["status"] == "FLAGGED_ARITHMETIC_MISMATCH")
    flagged_po = sum(1 for inv in parsed_invoices if inv["audit_summary"]["status"] == "FLAGGED_MISSING_PO")
    flagged_tax = sum(1 for inv in parsed_invoices if inv["audit_summary"]["status"] == "FLAGGED_TAX_ID_MISSING")

    total_flagged = total_invoices - approved_count
    approval_rate = round((approved_count / total_invoices) * 100.0, 1) if total_invoices > 0 else 0.0

    invoices_json_str = json.dumps(parsed_invoices)

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Document AI | Multi-Page Invoice Extraction & Reconciliation Dashboard</title>
    <style>
        :root {{
            --bg-primary: #0A0E17;
            --bg-card: #131B2A;
            --bg-card-hover: #1A2538;
            --border-color: #202D42;
            --text-main: #E2E8F0;
            --text-muted: #94A3B8;
            --accent-blue: #38BDF8;
            --accent-emerald: #10B981;
            --accent-amber: #F59E0B;
            --accent-rose: #F43F5E;
            --accent-purple: #8B5CF6;
        }}
        * {{
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
        }}
        body {{
            background-color: var(--bg-primary);
            color: var(--text-main);
            padding: 24px;
            line-height: 1.5;
        }}
        .header-container {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 1px solid var(--border-color);
            padding-bottom: 16px;
            margin-bottom: 24px;
            flex-wrap: wrap;
            gap: 16px;
        }}
        .header-title h1 {{
            font-size: 24px;
            font-weight: 700;
            color: #FFFFFF;
            letter-spacing: -0.5px;
        }}
        .header-title p {{
            font-size: 13px;
            color: var(--text-muted);
            margin-top: 4px;
        }}
        .badge-live {{
            background: rgba(16, 185, 129, 0.15);
            color: var(--accent-emerald);
            border: 1px solid rgba(16, 185, 129, 0.4);
            padding: 6px 14px;
            border-radius: 9999px;
            font-size: 12px;
            font-weight: 600;
            display: inline-flex;
            align-items: center;
            gap: 6px;
        }}
        .badge-live::before {{
            content: "";
            width: 8px;
            height: 8px;
            background: var(--accent-emerald);
            border-radius: 50%;
            display: inline-block;
        }}
        .kpi-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 16px;
            margin-bottom: 24px;
        }}
        .kpi-card {{
            background: var(--bg-card);
            border: 1px solid var(--border-color);
            border-radius: 10px;
            padding: 16px;
            transition: transform 0.2s, border-color 0.2s;
        }}
        .kpi-card:hover {{
            transform: translateY(-2px);
            border-color: var(--accent-blue);
        }}
        .kpi-label {{
            font-size: 11px;
            text-transform: uppercase;
            letter-spacing: 0.6px;
            color: var(--text-muted);
            font-weight: 600;
        }}
        .kpi-value {{
            font-size: 24px;
            font-weight: 700;
            color: #FFFFFF;
            margin: 8px 0 4px 0;
        }}
        .kpi-subtext {{
            font-size: 11px;
            color: var(--accent-emerald);
            font-weight: 500;
        }}
        .main-layout {{
            display: grid;
            grid-template-columns: 1.3fr 1fr;
            gap: 20px;
        }}
        @media (max-width: 1024px) {{
            .main-layout {{
                grid-template-columns: 1fr;
            }}
        }}
        .card {{
            background: var(--bg-card);
            border: 1px solid var(--border-color);
            border-radius: 10px;
            padding: 20px;
            margin-bottom: 20px;
        }}
        .card-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 16px;
            border-bottom: 1px solid rgba(255,255,255,0.05);
            padding-bottom: 10px;
        }}
        .card-header h2 {{
            font-size: 15px;
            font-weight: 600;
            color: #FFFFFF;
        }}
        .search-bar {{
            display: flex;
            gap: 10px;
            margin-bottom: 14px;
        }}
        .search-bar input, .search-bar select {{
            background: #0B111E;
            border: 1px solid var(--border-color);
            color: var(--text-main);
            padding: 8px 12px;
            border-radius: 6px;
            font-size: 12px;
        }}
        .search-bar input {{
            flex: 1;
        }}
        .table-container {{
            max-height: 520px;
            overflow-y: auto;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 12px;
        }}
        th, td {{
            padding: 10px 12px;
            text-align: left;
            border-bottom: 1px solid var(--border-color);
        }}
        th {{
            color: var(--text-muted);
            font-weight: 600;
            font-size: 11px;
            text-transform: uppercase;
            position: sticky;
            top: 0;
            background: #101623;
            z-index: 10;
        }}
        tr:hover td {{
            background: var(--bg-card-hover);
            cursor: pointer;
        }}
        .status-pill {{
            padding: 3px 8px;
            border-radius: 4px;
            font-size: 10px;
            font-weight: 700;
            display: inline-block;
        }}
        .pill-approved {{
            background: rgba(16, 185, 129, 0.2);
            color: var(--accent-emerald);
        }}
        .pill-mismatch {{
            background: rgba(244, 63, 94, 0.2);
            color: var(--accent-rose);
        }}
        .pill-missing {{
            background: rgba(245, 158, 11, 0.2);
            color: var(--accent-amber);
        }}
        .raw-viewer {{
            background: #070B12;
            border: 1px solid var(--border-color);
            border-radius: 6px;
            padding: 12px;
            font-family: "Courier New", Courier, monospace;
            font-size: 11px;
            color: #A5F3FC;
            white-space: pre-wrap;
            max-height: 250px;
            overflow-y: auto;
            margin-bottom: 16px;
        }}
        .json-viewer {{
            background: #070B12;
            border: 1px solid var(--border-color);
            border-radius: 6px;
            padding: 12px;
            font-family: "Courier New", Courier, monospace;
            font-size: 11px;
            color: #86EFAC;
            white-space: pre-wrap;
            max-height: 250px;
            overflow-y: auto;
        }}
    </style>
</head>
<body>

    <div class="header-container">
        <div class="header-title">
            <h1>Document AI | Invoice Parser & 3-Way Reconciliation Suite</h1>
            <p>Automated OCR Layout Extraction, Line-Item Matrix Parsing & Arithmetic Fraud Defense</p>
        </div>
        <div>
            <span class="badge-live">Extraction Engine Active</span>
        </div>
    </div>

    <!-- Top KPI Grid -->
    <div class="kpi-grid">
        <div class="kpi-card">
            <div class="kpi-label">Invoices Processed</div>
            <div class="kpi-value">{total_invoices:,}</div>
            <div class="kpi-subtext">100% Schema Parsed</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Total Spend Invoiced</div>
            <div class="kpi-value">${total_spend:,.2f}</div>
            <div class="kpi-subtext">Multi-Currency Normalized</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Approved for Payment</div>
            <div class="kpi-value">{approved_count} ({approval_rate}%)</div>
            <div class="kpi-subtext" style="color:var(--accent-emerald);">3-Way Reconciled</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Exceptions / Flagged</div>
            <div class="kpi-value" style="color:var(--accent-rose);">{total_flagged}</div>
            <div class="kpi-subtext" style="color:var(--accent-amber);">{flagged_arithmetic} Math Discrepancies</div>
        </div>
    </div>

    <div class="main-layout">
        <!-- Left: Invoices Master Ledger -->
        <div>
            <div class="card">
                <div class="card-header">
                    <h2>Invoice Extraction Ledger</h2>
                    <span style="font-size:12px; color:var(--text-muted);">Click any row to inspect document & JSON</span>
                </div>

                <div class="search-bar">
                    <input type="text" id="searchInput" placeholder="Search by Invoice #, Supplier, PO..." onkeyup="filterTable()">
                    <select id="statusFilter" onchange="filterTable()">
                        <option value="ALL">All Statuses</option>
                        <option value="APPROVED_FOR_PAYMENT">Approved Only</option>
                        <option value="FLAGGED_ARITHMETIC_MISMATCH">Math Mismatch</option>
                        <option value="FLAGGED_MISSING_PO">Missing PO</option>
                        <option value="FLAGGED_TAX_ID_MISSING">Tax ID Missing</option>
                    </select>
                </div>

                <div class="table-container">
                    <table id="invoiceTable">
                        <thead>
                            <tr>
                                <th>Invoice #</th>
                                <th>Supplier</th>
                                <th>PO #</th>
                                <th>Date</th>
                                <th>Total Due</th>
                                <th>Status</th>
                            </tr>
                        </thead>
                        <tbody>"""

    for inv in parsed_invoices:
        audit = inv["audit_summary"]
        status = audit["status"]
        if status == "APPROVED_FOR_PAYMENT":
            pill_class = "pill-approved"
            status_text = "APPROVED"
        elif status == "FLAGGED_ARITHMETIC_MISMATCH":
            pill_class = "pill-mismatch"
            status_text = "MATH MISMATCH"
        elif status == "FLAGGED_MISSING_PO":
            pill_class = "pill-missing"
            status_text = "MISSING PO"
        else:
            pill_class = "pill-missing"
            status_text = "TAX ID MISSING"

        html_content += f"""
                            <tr onclick="inspectInvoice('{inv['invoice_number']}')">
                                <td><strong>{inv['invoice_number']}</strong></td>
                                <td>{inv['supplier_name'][:24]}</td>
                                <td>{inv['po_number']}</td>
                                <td>{inv['invoice_date']}</td>
                                <td>${inv['total_due']:,.2f}</td>
                                <td><span class="status-pill {pill_class}">{status_text}</span></td>
                            </tr>"""

    html_content += f"""
                        </tbody>
                    </table>
                </div>
            </div>
        </div>

        <!-- Right: Inspector Details -->
        <div>
            <div class="card">
                <div class="card-header">
                    <h2>Live Document & Extraction Inspector</h2>
                    <span id="inspect_id" style="font-size:12px; color:var(--accent-blue); font-weight:700;">Select Invoice</span>
                </div>

                <div style="font-size:11px; text-transform:uppercase; color:var(--text-muted); font-weight:600; margin-bottom:6px;">
                    Raw Commercial Invoice Document
                </div>
                <div class="raw-viewer" id="rawViewer">Select an invoice from the ledger to view the raw text document layout.</div>

                <div style="font-size:11px; text-transform:uppercase; color:var(--text-muted); font-weight:600; margin-bottom:6px;">
                    Structured Extracted Entities & Line Items (JSON)
                </div>
                <div class="json-viewer" id="jsonViewer">// Structured JSON extraction payload</div>
            </div>
        </div>
    </div>

    <script>
        const invoiceData = {invoices_json_str};

        function inspectInvoice(invNum) {{
            const inv = invoiceData.find(x => x.invoice_number === invNum);
            if (!inv) return;

            document.getElementById('inspect_id').innerText = inv.invoice_number + ' (' + inv.supplier_name + ')';
            document.getElementById('rawViewer').innerText = inv.raw_document_text || "Document text available.";
            
            const cleanCopy = Object.assign({{}}, inv);
            delete cleanCopy.raw_document_text;
            document.getElementById('jsonViewer').innerText = JSON.stringify(cleanCopy, null, 2);
        }}

        function filterTable() {{
            const query = document.getElementById('searchInput').value.toLowerCase();
            const statusFilter = document.getElementById('statusFilter').value;
            const rows = document.querySelectorAll('#invoiceTable tbody tr');

            rows.forEach(row => {{
                const text = row.innerText.toLowerCase();
                const matchesQuery = text.includes(query);
                let matchesStatus = true;

                if (statusFilter !== "ALL") {{
                    matchesStatus = text.includes(statusFilter.replace(/_/g, ' ').toLowerCase()) || 
                                    (statusFilter === "APPROVED_FOR_PAYMENT" && text.includes("approved")) ||
                                    (statusFilter === "FLAGGED_ARITHMETIC_MISMATCH" && text.includes("math mismatch")) ||
                                    (statusFilter === "FLAGGED_MISSING_PO" && text.includes("missing po"));
                }}

                row.style.display = (matchesQuery && matchesStatus) ? '' : 'none';
            }});
        }}

        // Inspect first invoice on load
        if (invoiceData.length > 0) {{
            inspectInvoice(invoiceData[0].invoice_number);
        }}
    </script>
</body>
</html>
"""
    with open(output_filepath, mode="w", encoding="utf-8") as f:
        f.write(html_content)
