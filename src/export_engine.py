"""
Module: Export Engine & Multi-Format Pack Generator
==================================================
Exports parsed invoice records, itemized transactions, and audit summaries
to CSV, JSON, and a styled OpenPyXL executive Excel ledger.
"""

import os
import csv
import json
from typing import List, Dict, Any
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

class ExportEngine:
    def __init__(self, exports_dir: str, reports_dir: str):
        self.exports_dir = exports_dir
        self.reports_dir = reports_dir
        os.makedirs(exports_dir, exist_ok=True)
        os.makedirs(reports_dir, exist_ok=True)

    def export_csvs(self, parsed_invoices: List[Dict[str, Any]], all_line_items: List[Dict[str, Any]]):
        # 1. Master Invoices CSV
        inv_csv_path = os.path.join(self.exports_dir, "parsed_invoices_master.csv")
        headers = [
            "invoice_number", "supplier_name", "tax_id", "invoice_date", "due_date",
            "po_number", "payment_terms", "currency", "subtotal", "discount",
            "tax_amount", "shipping_amount", "total_due", "audit_status", "risk_level"
        ]
        with open(inv_csv_path, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            writer.writeheader()
            for inv in parsed_invoices:
                audit = inv["audit_summary"]
                writer.writerow({
                    "invoice_number": inv["invoice_number"],
                    "supplier_name": inv["supplier_name"],
                    "tax_id": inv["tax_id"],
                    "invoice_date": inv["invoice_date"],
                    "due_date": inv["due_date"],
                    "po_number": inv["po_number"],
                    "payment_terms": inv["payment_terms"],
                    "currency": inv["currency"],
                    "subtotal": inv["subtotal"],
                    "discount": inv["discount"],
                    "tax_amount": inv["tax_amount"],
                    "shipping_amount": inv["shipping_amount"],
                    "total_due": inv["total_due"],
                    "audit_status": audit["status"],
                    "risk_level": audit["risk_level"]
                })

        # 2. Line Items CSV
        lines_csv_path = os.path.join(self.exports_dir, "parsed_invoice_line_items.csv")
        line_headers = [
            "invoice_number", "line_item_id", "sku", "description",
            "quantity", "unit_rate", "line_amount", "is_line_valid"
        ]
        with open(lines_csv_path, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=line_headers)
            writer.writeheader()
            for li in all_line_items:
                writer.writerow({
                    "invoice_number": li["invoice_number"],
                    "line_item_id": li["line_item_id"],
                    "sku": li["sku"],
                    "description": li["description"],
                    "quantity": li["quantity"],
                    "unit_rate": li["unit_rate"],
                    "line_amount": li["line_amount"],
                    "is_line_valid": li["is_line_valid"]
                })

    def export_json_audit(self, parsed_invoices: List[Dict[str, Any]]):
        json_path = os.path.join(self.reports_dir, "invoice_reconciliation_audit.json")
        with open(json_path, mode="w", encoding="utf-8") as f:
            json.dump(parsed_invoices, f, indent=2)

    def export_excel_pack(self, parsed_invoices: List[Dict[str, Any]], all_line_items: List[Dict[str, Any]]):
        excel_path = os.path.join(self.exports_dir, "Invoice_Processing_and_Audit_Pack.xlsx")
        wb = openpyxl.Workbook()

        # Styles
        navy_header_fill = PatternFill(start_color="1E3E62", end_color="1E3E62", fill_type="solid")
        approved_fill = PatternFill(start_color="D1FAE5", end_color="D1FAE5", fill_type="solid")
        flagged_fill = PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid")
        header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        regular_font = Font(name="Calibri", size=10)
        bold_font = Font(name="Calibri", size=10, bold=True)
        thin_border = Border(
            left=Side(style='thin', color="E2E8F0"),
            right=Side(style='thin', color="E2E8F0"),
            top=Side(style='thin', color="E2E8F0"),
            bottom=Side(style='thin', color="E2E8F0")
        )

        # Tab 1: Invoice Master Ledger
        ws1 = wb.active
        ws1.title = "Invoice Ledger"
        ws1.views.sheetView[0].showGridLines = True

        headers1 = [
            "Invoice #", "Supplier Name", "Tax ID", "Date", "Due Date",
            "PO Number", "Terms", "Curr", "Subtotal", "Tax", "Total Due", "Audit Status", "Risk"
        ]
        ws1.append(headers1)
        for col_idx in range(1, len(headers1) + 1):
            cell = ws1.cell(row=1, column=col_idx)
            cell.fill = navy_header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center")

        for row_idx, inv in enumerate(parsed_invoices, start=2):
            audit = inv["audit_summary"]
            status = audit["status"]
            ws1.append([
                inv["invoice_number"],
                inv["supplier_name"],
                inv["tax_id"],
                inv["invoice_date"],
                inv["due_date"],
                inv["po_number"],
                inv["payment_terms"],
                inv["currency"],
                inv["subtotal"],
                inv["tax_amount"],
                inv["total_due"],
                status,
                audit["risk_level"]
            ])

            # Apply row formatting & currency numbers
            status_cell = ws1.cell(row=row_idx, column=12)
            if status == "APPROVED_FOR_PAYMENT":
                status_cell.fill = approved_fill
            else:
                status_cell.fill = flagged_fill

            for c in range(1, 14):
                ws1.cell(row=row_idx, column=c).border = thin_border
                ws1.cell(row=row_idx, column=c).font = regular_font
            
            # Format numbers
            ws1.cell(row=row_idx, column=9).number_format = '#,##0.00'
            ws1.cell(row=row_idx, column=10).number_format = '#,##0.00'
            ws1.cell(row=row_idx, column=11).number_format = '#,##0.00'

        # Tab 2: Line Items
        ws2 = wb.create_sheet(title="Line Items")
        ws2.views.sheetView[0].showGridLines = True
        headers2 = ["Invoice #", "Line ID", "SKU", "Description", "Quantity", "Unit Rate", "Line Amount", "Valid"]
        ws2.append(headers2)
        for col_idx in range(1, len(headers2) + 1):
            cell = ws2.cell(row=1, column=col_idx)
            cell.fill = navy_header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center")

        for r_idx, li in enumerate(all_line_items, start=2):
            ws2.append([
                li["invoice_number"],
                li["line_item_id"],
                li["sku"],
                li["description"],
                li["quantity"],
                li["unit_rate"],
                li["line_amount"],
                "YES" if li["is_line_valid"] else "NO"
            ])
            for c in range(1, 9):
                ws2.cell(row=r_idx, column=c).border = thin_border
                ws2.cell(row=r_idx, column=c).font = regular_font
            ws2.cell(row=r_idx, column=6).number_format = '#,##0.00'
            ws2.cell(row=r_idx, column=7).number_format = '#,##0.00'

        # Auto-adjust column widths
        for ws in [ws1, ws2]:
            for col in ws.columns:
                max_len = max(len(str(cell.value or '')) for cell in col)
                col_letter = get_column_letter(col[0].column)
                ws.column_dimensions[col_letter].width = max(max_len + 3, 11)

        wb.save(excel_path)
