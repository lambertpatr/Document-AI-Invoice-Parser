---
name: document-ai-invoice-reconciler
description: Extract tabular line items, parse key-value totals, and perform 3-way arithmetic and PO reconciliation audit on commercial invoices.
triggers:
  - parse invoice
  - extract invoice line items
  - reconcile invoice
  - invoice 3-way matching
  - audit invoice
---

# Document AI Invoice Parser & 3-Way Reconciliation Engine

High-performance Document AI skill for extracting entities, parsing complex tabular line items (SKU, description, quantity, unit rate, amount), and auditing mathematical integrity and Purchase Order (PO) 3-way matching on commercial invoices.

## When to Use This Skill
- When the user asks to parse or extract line items, taxes, discounts, or totals from an invoice file or invoice text.
- When performing 3-way arithmetic reconciliation ($\sum (\text{Qty} \times \text{Rate}) = \text{Subtotal}$ and $\text{Subtotal} - \text{Discount} + \text{Tax} + \text{Shipping} = \text{Total Due}$).
- When checking invoice compliance against registered Tax IDs (EIN, VAT, CVR) and PO references.
- When generating financial audit packs in CSV, formatted Excel (`.xlsx`), JSON, or an interactive HTML5 Document AI inspection dashboard.

## Core Capabilities
1. **Multi-Zone Layout Parsing**: Automatically separates document headers, line-item table matrices, summary blocks, and payment terms.
2. **Tabular Line-Item Extraction**: Robust regex and coordinate-free matrix parser extracting SKU, product description, quantity, unit rate, and extended line totals.
3. **3-Way Arithmetic Audit**: Flags rounding anomalies, mismatched line sums ($\pm \$0.05$ tolerance), unapproved PO numbers, or missing tax identifiers.
4. **Export Engine**: Emits itemized CSV ledgers, OpenPyXL accounting workbooks with styled status flags, and comprehensive JSON audit trails.

## Usage & Execution

### 1. Batch Execution (Entire Invoices Directory)
Process all invoice text/PDF files in a target directory:
```bash
python3 run_pipeline.py --corpus ./data/invoices_corpus --output ./exports
```

### 2. Single Invoice Parsing & Audit
Process a single invoice file and receive direct JSON output in stdout:
```bash
python3 run_pipeline.py --file path/to/invoice.txt --json
```

### 3. Generate Interactive HTML5 Audit Dashboard
View the side-by-side raw document layout vs. extracted line items:
```bash
python3 run_pipeline.py --dashboard
```

## Audit Status Codes
- `APPROVED_FOR_PAYMENT`: Arithmetic perfectly matches, valid PO reference present, valid Tax ID found.
- `FLAGGED_ARITHMETIC_MISMATCH`: Line item sum or grand total math discrepancy detected.
- `FLAGGED_MISSING_PO`: Purchase order reference is unlinked, invalid, or missing.
- `FLAGGED_TAX_ID_MISSING`: Supplier Tax/VAT/EIN identifier absent from document.
