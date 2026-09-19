"""
Module: Tabular Line-Item Extraction Engine
==========================================
Extracts structured line items (SKU, Description, Quantity, Unit Rate, Line Total)
from fixed-width and whitespace-delimited table blocks.
"""

import re
from typing import List, Dict, Any
from src.regex_parser import RegexInvoiceParser

class TableExtractor:
    @staticmethod
    def extract_line_items(table_text: str, invoice_number: str) -> List[Dict[str, Any]]:
        lines = table_text.splitlines()
        items = []

        line_pattern = re.compile(
            r"^([A-Z0-9-_]+)\s+(.+?)\s+([\d,.]+)\s+([$€£]?[\d,.]+)\s+([$€£]?[\d,.]+)$"
        )

        for line_num, line in enumerate(lines, 1):
            line_str = line.strip()
            if not line_str or line_str.startswith("---") or line_str.startswith("==="):
                continue

            match = line_pattern.match(line_str)
            if match:
                sku = match.group(1).strip()
                description = match.group(2).strip()
                qty_raw = match.group(3).strip()
                rate_raw = match.group(4).strip()
                amount_raw = match.group(5).strip()

                qty = RegexInvoiceParser.clean_amount(qty_raw)
                unit_rate = RegexInvoiceParser.clean_amount(rate_raw)
                line_amount = RegexInvoiceParser.clean_amount(amount_raw)

                # Check line arithmetic
                expected_amount = round(qty * unit_rate, 2)
                is_line_arithmetic_valid = abs(expected_amount - line_amount) <= 0.05

                items.append({
                    "invoice_number": invoice_number,
                    "line_item_id": f"{invoice_number}-L{line_num:02d}",
                    "sku": sku,
                    "description": description,
                    "quantity": qty,
                    "unit_rate": round(unit_rate, 2),
                    "line_amount": round(line_amount, 2),
                    "expected_amount": expected_amount,
                    "is_line_valid": is_line_arithmetic_valid
                })

        return items
