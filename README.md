# Document AI: Enterprise Invoice Parser & 3-Way Reconciliation Engine

A high-performance Python Document AI pipeline engineered for automated OCR text layout segmentation, multi-currency line-item table parsing, and 3-way mathematical reconciliation audit.

---

## 1. Architecture & Capabilities

```
Document-AI-Invoice-Parser/
├── run_pipeline.py                 # Master execution orchestrator
├── generate_invoice_corpus.py     # Multi-vendor commercial invoice generator
├── generate_invoice_dashboard.py  # Interactive HTML5 extraction & reconciliation viewer
├── src/
│   ├── document_loader.py         # Structural layout zoning (Header, Table, Summary, Footer)
│   ├── regex_parser.py            # Key-value entity & monetary total extractor
│   ├── table_extractor.py         # Dynamic tabular line-item matrix parser
│   ├── math_reconciler_and_validator.py # 3-way arithmetic & PO authorization audit
│   └── export_engine.py           # Multi-tab OpenPyXL Excel & CSV export generator
├── data/
│   └── invoices_corpus/           # Raw multi-page commercial invoice text documents
├── exports/
│   ├── parsed_invoices_master.csv
│   ├── parsed_invoice_line_items.csv
│   └── Invoice_Processing_and_Audit_Pack.xlsx
└── reports/
    ├── invoice_reconciliation_audit.json
    └── document_ai_invoice_dashboard.html
```

---

## 2. 3-Way Reconciliation Rules

1. **Line-Item Arithmetic Integrity**: Validates $\sum (\text{Quantity} \times \text{Unit Rate}) = \text{Subtotal}$ within $\pm \$0.05$ cents tolerance.
2. **Grand Total Cross-Field Calculation**: Reconciles $\text{Subtotal} - \text{Discount} + \text{Tax} + \text{Shipping} = \text{Total Due}$.
3. **Purchase Order Verification**: Flags missing, unlinked, or unapproved PO reference numbers.
4. **Supplier Tax ID Validation**: Verifies EIN, VAT, or CVR identifier presence against registered supplier masters.

---

## 3. Deliverables & Outputs

- **Structured Invoices CSV**: Master registry with metadata, payment terms, and status flags.
- **Itemized Line Items CSV**: Granular SKU, description, quantity, and unit rate breakdown.
- **Executive Excel Workbook**: Multi-tab formatted financial pack with color-coded approval statuses and formatted accounting numbers (`#,##0.00`).
- **Interactive Document AI Dashboard**: High-contrast HTML5 dashboard with search filters and a live side-by-side raw document vs. extracted JSON inspector.

---

## 4. Quickstart & Execution

```bash
# Process invoice corpus, audit arithmetic, and generate reports
python3 run_pipeline.py
```

To view the dashboard, open `reports/document_ai_invoice_dashboard.html` in any web browser.
