"""
Module: Lexical & Regex Entity Parser
====================================
Extracts key-value header entities, dates, tax identifiers, payment terms,
and monetary totals using defensive multi-pattern regex matching.
"""

import re
from typing import Dict, Any, Optional

class RegexInvoiceParser:
    @staticmethod
    def clean_amount(val_str: Optional[str]) -> float:
        if not val_str:
            return 0.0
        # Remove currency symbols, commas, spaces
        cleaned = re.sub(r"[^\d.-]", "", val_str)
        try:
            return float(cleaned)
        except ValueError:
            return 0.0

    @staticmethod
    def parse_header_and_totals(doc: Dict[str, Any]) -> Dict[str, Any]:
        raw_text = doc["raw_text"]
        header_text = doc["header_section"]
        summary_text = doc["summary_section"]

        # 1. Supplier Name
        supplier_match = re.search(r"SUPPLIER:\s*(.+)", header_text)
        supplier_name = supplier_match.group(1).strip() if supplier_match else "UNKNOWN_SUPPLIER"

        # 2. Supplier Tax ID
        tax_id_match = re.search(r"TAX ID:\s*([A-Z0-9-]+)", header_text)
        tax_id = tax_id_match.group(1).strip() if tax_id_match else "NOT_PROVIDED"

        # 3. Invoice Number
        inv_num_match = re.search(r"INVOICE NUMBER:\s*([A-Z0-9-]+)", header_text)
        invoice_number = inv_num_match.group(1).strip() if inv_num_match else "UNKNOWN_INV"

        # 4. Invoice Date
        inv_date_match = re.search(r"DATE:\s*(\d{4}-\d{2}-\d{2})", header_text)
        invoice_date = inv_date_match.group(1).strip() if inv_date_match else ""

        # 5. Due Date
        due_date_match = re.search(r"DUE DATE:\s*(\d{4}-\d{2}-\d{2})", header_text)
        due_date = due_date_match.group(1).strip() if due_date_match else ""

        # 6. Purchase Order Number
        po_match = re.search(r"PURCHASE ORDER:\s*([A-Z0-9-_]+)", header_text)
        po_number = po_match.group(1).strip() if po_match else "MISSING_PO"

        # 7. Payment Terms
        terms_match = re.search(r"PAYMENT TERMS:\s*([A-Za-z0-9 ]+?)\s+CURRENCY:", header_text)
        payment_terms = terms_match.group(1).strip() if terms_match else "Net 30"

        # 8. Currency Code
        curr_match = re.search(r"CURRENCY:\s*([A-Z]{3})", header_text)
        currency = curr_match.group(1).strip() if curr_match else "USD"

        # 9. Totals Section
        subtotal_match = re.search(r"SUBTOTAL:\s*([^\n]+)", summary_text)
        subtotal = RegexInvoiceParser.clean_amount(subtotal_match.group(1)) if subtotal_match else 0.0

        discount_match = re.search(r"DISCOUNT:\s*([^\n]+)", summary_text)
        discount = RegexInvoiceParser.clean_amount(discount_match.group(1)) if discount_match else 0.0

        tax_match = re.search(r"TAX / VAT.*:\s*([^\n]+)", summary_text)
        tax_amount = RegexInvoiceParser.clean_amount(tax_match.group(1)) if tax_match else 0.0

        shipping_match = re.search(r"SHIPPING & FREIGHT:\s*([^\n]+)", summary_text)
        shipping_amount = RegexInvoiceParser.clean_amount(shipping_match.group(1)) if shipping_match else 0.0

        total_due_match = re.search(r"TOTAL DUE:\s*([^\n]+)", summary_text)
        total_due = RegexInvoiceParser.clean_amount(total_due_match.group(1)) if total_due_match else 0.0

        return {
            "invoice_number": invoice_number,
            "supplier_name": supplier_name,
            "tax_id": tax_id,
            "invoice_date": invoice_date,
            "due_date": due_date,
            "po_number": po_number,
            "payment_terms": payment_terms,
            "currency": currency,
            "subtotal": round(subtotal, 2),
            "discount": round(discount, 2),
            "tax_amount": round(tax_amount, 2),
            "shipping_amount": round(shipping_amount, 2),
            "total_due": round(total_due, 2)
        }
