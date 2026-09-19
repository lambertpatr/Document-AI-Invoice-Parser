"""
Module: Mathematical Reconciler & 3-Way Audit Engine
===================================================
Verifies line-item mathematical sums against declared subtotals and computes
cross-field reconciliation deltas to block fraudulent or malformed invoices.
"""

from typing import Dict, List, Any, Tuple

class MathReconciler:
    TOLERANCE = 0.05  # 5 cents tolerance for floating point / rounding

    @staticmethod
    def audit_invoice(header_data: Dict[str, Any], line_items: List[Dict[str, Any]]) -> Dict[str, Any]:
        subtotal = header_data["subtotal"]
        discount = header_data["discount"]
        tax = header_data["tax_amount"]
        shipping = header_data["shipping_amount"]
        total_due = header_data["total_due"]

        # 1. Sum of line items
        calc_line_sum = round(sum(item["line_amount"] for item in line_items), 2)
        line_sum_diff = round(abs(calc_line_sum - subtotal), 2)
        is_line_sum_valid = line_sum_diff <= MathReconciler.TOLERANCE

        # 2. Calculated Grand Total
        calc_grand_total = round(subtotal - discount + tax + shipping, 2)
        grand_total_diff = round(abs(calc_grand_total - total_due), 2)
        is_grand_total_valid = grand_total_diff <= MathReconciler.TOLERANCE

        # 3. PO Number Check
        po_num = header_data["po_number"]
        has_valid_po = po_num not in ["MISSING_PO", "NOT_PROVIDED", "", "N/A"]

        # 4. Tax ID Check
        tax_id = header_data["tax_id"]
        has_valid_tax_id = tax_id not in ["NOT_PROVIDED", "NOT PROVIDED", "", "UNKNOWN"]

        # Decision Policy Matrix
        reasons = []
        if not is_line_sum_valid:
            reasons.append(f"Line items sum ({calc_line_sum}) differs from Subtotal ({subtotal}) by {line_sum_diff}")
        if not is_grand_total_valid:
            reasons.append(f"Declared Total ({total_due}) differs from Calculated Total ({calc_grand_total}) by {grand_total_diff}")
        if not has_valid_po:
            reasons.append("Missing required Purchase Order (PO) authorization reference")
        if not has_valid_tax_id:
            reasons.append("Supplier Tax Identification Number (TIN/EIN/VAT) is missing or unverified")

        if not is_grand_total_valid or not is_line_sum_valid:
            status = "FLAGGED_ARITHMETIC_MISMATCH"
            risk_level = "CRITICAL"
        elif not has_valid_po:
            status = "FLAGGED_MISSING_PO"
            risk_level = "HIGH"
        elif not has_valid_tax_id:
            status = "FLAGGED_TAX_ID_MISSING"
            risk_level = "MEDIUM"
        else:
            status = "APPROVED_FOR_PAYMENT"
            risk_level = "LOW"

        return {
            "invoice_number": header_data["invoice_number"],
            "status": status,
            "risk_level": risk_level,
            "calculated_line_sum": calc_line_sum,
            "declared_subtotal": subtotal,
            "calculated_grand_total": calc_grand_total,
            "declared_total_due": total_due,
            "discrepancy_amount": grand_total_diff if not is_grand_total_valid else line_sum_diff,
            "is_line_sum_valid": is_line_sum_valid,
            "is_grand_total_valid": is_grand_total_valid,
            "has_valid_po": has_valid_po,
            "has_valid_tax_id": has_valid_tax_id,
            "audit_flags": reasons
        }
