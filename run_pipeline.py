#!/usr/bin/env python3
"""
Master Document AI Pipeline Orchestrator
=======================================
Executes the complete Document AI Invoice Extraction & 3-Way Reconciliation Suite:
1. Ingests raw multi-format invoice document text
2. Extracts key entities, tax IDs, and monetary sums
3. Parses line-item tables with quantity & unit rate extraction
4. Audits 3-way mathematical reconciliation and flags anomalies
5. Exports CSVs, JSON audits, and formatted OpenPyXL Excel workbooks
6. Generates interactive HTML5 Document AI Dashboard
"""

import os
import sys
import time
import json
import argparse

WORKSPACE_DIR = os.path.dirname(os.path.abspath(__file__))
if WORKSPACE_DIR not in sys.path:
    sys.path.insert(0, WORKSPACE_DIR)

from src.document_loader import DocumentLoader
from src.regex_parser import RegexInvoiceParser
from src.table_extractor import TableExtractor
from src.math_reconciler_and_validator import MathReconciler
from src.export_engine import ExportEngine
from generate_invoice_dashboard import generate_invoice_html_dashboard

def parse_single_file(filepath: str, as_json: bool = False):
    """Processes a single invoice text file and returns parsed entities & audit summary."""
    if not os.path.exists(filepath):
        print(f"Error: File not found at {filepath}", file=sys.stderr)
        sys.exit(1)

    dirname = os.path.dirname(filepath) or "."
    filename = os.path.basename(filepath)
    loader = DocumentLoader(dirname)
    doc = loader.load_document(filename)

    header_data = RegexInvoiceParser.parse_header_and_totals(doc)
    inv_num = header_data["invoice_number"]
    line_items = TableExtractor.extract_line_items(doc["table_section"], inv_num)
    audit_summary = MathReconciler.audit_invoice(header_data, line_items)

    result = {
        "invoice_number": inv_num,
        "vendor_name": header_data.get("vendor_name"),
        "purchase_order": header_data.get("purchase_order"),
        "tax_id": header_data.get("tax_id"),
        "currency": header_data.get("currency"),
        "subtotal": header_data.get("subtotal"),
        "tax_amount": header_data.get("tax_amount"),
        "discount_amount": header_data.get("discount_amount"),
        "shipping_amount": header_data.get("shipping_amount"),
        "total_due": header_data.get("total_due"),
        "audit_status": audit_summary.get("status"),
        "audit_discrepancy": audit_summary.get("discrepancy", 0.0),
        "audit_notes": audit_summary.get("notes", []),
        "line_items_count": len(line_items),
        "line_items": line_items
    }

    if as_json:
        print(json.dumps(result, indent=2))
    else:
        print("\n" + "=" * 60)
        print(f" INVOICE AUDIT REPORT: {inv_num}")
        print("=" * 60)
        print(f" Vendor:          {result['vendor_name']}")
        print(f" PO Number:       {result['purchase_order']}")
        print(f" Tax ID:          {result['tax_id']}")
        print(f" Status:          {result['audit_status']}")
        print(f" Total Due:       {result['currency']} {result['total_due']:,.2f}")
        print(f" Line Items:      {result['line_items_count']}")
        print("-" * 60)
        for idx, item in enumerate(line_items, 1):
            print(f"  [{idx}] SKU: {item.get('sku')} | Qty: {item.get('quantity')} | Rate: {item.get('unit_rate')} | Total: {item.get('line_total')}")
        print("=" * 60)

    return result

def main():
    parser = argparse.ArgumentParser(description="Document AI Invoice Parser & 3-Way Reconciliation CLI")
    parser.add_argument("--file", "-f", type=str, help="Process a single invoice file")
    parser.add_argument("--json", action="store_true", help="Output results in JSON format")
    parser.add_argument("--corpus", "-c", type=str, default=os.path.join(WORKSPACE_DIR, "data", "invoices_corpus"), help="Path to corpus directory")
    parser.add_argument("--exports", "-e", type=str, default=os.path.join(WORKSPACE_DIR, "exports"), help="Path to exports directory")
    parser.add_argument("--reports", "-r", type=str, default=os.path.join(WORKSPACE_DIR, "reports"), help="Path to reports directory")
    args = parser.parse_args()

    if args.file:
        parse_single_file(args.file, as_json=args.json)
        return

    print("=" * 85)
    print("      DOCUMENT AI | INVOICE PARSER & 3-WAY RECONCILIATION ENGINE")
    print("=" * 85)

    start_time = time.time()
    corpus_dir = args.corpus
    exports_dir = args.exports
    reports_dir = args.reports

    # 1. Check or Generate Corpus
    if not os.path.exists(corpus_dir) or len(os.listdir(corpus_dir)) == 0:
        print("\n[STEP 1/5] Invoices corpus not found. Generating synthetic corpus...")
        from generate_invoice_corpus import generate_invoice_corpus
        generate_invoice_corpus(150)
    else:
        print(f"\n[STEP 1/5] Ingesting invoice documents from: {corpus_dir}")

    loader = DocumentLoader(corpus_dir)
    doc_files = loader.list_documents()
    print(f" -> Found {len(doc_files)} invoice documents to process.")

    # 2. Process and Parse Documents
    print("\n[STEP 2/5] Parsing Layouts, Headers, and Line-Item Tables...")
    parsed_invoices = []
    all_line_items = []

    for filename in doc_files:
        doc = loader.load_document(filename)
        header_data = RegexInvoiceParser.parse_header_and_totals(doc)
        inv_num = header_data["invoice_number"]

        line_items = TableExtractor.extract_line_items(doc["table_section"], inv_num)
        audit_summary = MathReconciler.audit_invoice(header_data, line_items)

        header_data["line_items"] = line_items
        header_data["audit_summary"] = audit_summary
        header_data["raw_document_text"] = doc["raw_text"]

        parsed_invoices.append(header_data)
        all_line_items.extend(line_items)

    print(f" -> Extracted {len(parsed_invoices)} invoices containing {len(all_line_items)} itemized line items.")

    # 3. 3-Way Reconciliation Summary
    print("\n[STEP 3/5] Executing 3-Way Mathematical Reconciliation Audit...")
    approved = sum(1 for inv in parsed_invoices if inv["audit_summary"]["status"] == "APPROVED_FOR_PAYMENT")
    math_flags = sum(1 for inv in parsed_invoices if inv["audit_summary"]["status"] == "FLAGGED_ARITHMETIC_MISMATCH")
    po_flags = sum(1 for inv in parsed_invoices if inv["audit_summary"]["status"] == "FLAGGED_MISSING_PO")
    tax_flags = sum(1 for inv in parsed_invoices if inv["audit_summary"]["status"] == "FLAGGED_TAX_ID_MISSING")
    
    total_spend = sum(inv["total_due"] for inv in parsed_invoices)
    print(f" -> Total Invoices:        {len(parsed_invoices)}")
    print(f" -> Approved for Payment:  {approved} ({(approved/len(parsed_invoices))*100:.1f}%)")
    print(f" -> Arithmetic Mismatches: {math_flags}")
    print(f" -> Missing POs:           {po_flags}")
    print(f" -> Tax ID Exceptions:     {tax_flags}")
    print(f" -> Total Invoiced Spend:  ${total_spend:,.2f}")

    # 4. Export Artifacts
    print("\n[STEP 4/5] Generating Production Artifacts, CSVs & Excel Ledger...")
    exporter = ExportEngine(exports_dir, reports_dir)
    exporter.export_csvs(parsed_invoices, all_line_items)
    exporter.export_json_audit(parsed_invoices)
    exporter.export_excel_pack(parsed_invoices, all_line_items)
    print(f" -> Invoices Master CSV:   {os.path.join(exports_dir, 'parsed_invoices_master.csv')}")
    print(f" -> Line Items CSV:        {os.path.join(exports_dir, 'parsed_invoice_line_items.csv')}")
    print(f" -> Audit Summary JSON:    {os.path.join(reports_dir, 'invoice_reconciliation_audit.json')}")
    print(f" -> Excel Workbook Pack:   {os.path.join(exports_dir, 'Invoice_Processing_and_Audit_Pack.xlsx')}")

    # 5. Generate HTML Dashboard
    print("\n[STEP 5/5] Generating Interactive Document AI Dashboard...")
    dashboard_path = os.path.join(reports_dir, "document_ai_invoice_dashboard.html")
    generate_invoice_html_dashboard(parsed_invoices, dashboard_path)
    print(f" -> HTML5 Dashboard:       {dashboard_path}")

    elapsed = round(time.time() - start_time, 2)
    print("\n" + "=" * 85)
    print(f"DOCUMENT AI PIPELINE EXECUTION COMPLETED IN {elapsed} SECONDS")
    print("=" * 85)

if __name__ == "__main__":
    main()
