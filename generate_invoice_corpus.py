#!/usr/bin/env python3
"""
Invoice Corpus Generator
========================
Generates a realistic corpus of 150 B2B enterprise supplier invoice text files
mimicking real-world PDF/OCR extractions across multi-national vendors, diverse
layouts, multi-currency schemes, line-item tables, and deliberate edge-case anomalies.
"""

import os
import random
import json
from datetime import datetime, timedelta

WORKSPACE_DIR = os.path.dirname(os.path.abspath(__file__))
CORPUS_DIR = os.path.join(WORKSPACE_DIR, "data", "invoices_corpus")

VENDORS = [
    {
        "name": "AWS Cloud Infrastructure Inc.",
        "address": "410 Terry Ave N, Seattle, WA 98109, USA",
        "tax_id": "US-EIN-91-1646860",
        "currency": "USD",
        "terms": "Net 30",
        "item_pool": [
            ("EC2-C5-XLARGE", "Compute Instance Cluster - Linux On-Demand Hours", 1440.0, 0.17),
            ("S3-STORAGE-STD", "Standard S3 Cloud Storage Provisioning (GB-Month)", 18500.0, 0.023),
            ("RDS-PG-MULTI-AZ", "Relational Database Postgres Multi-AZ High Availability", 720.0, 0.38),
            ("CLOUDFRONT-CDN", "Data Transfer Out to Global Edge Locations (GB)", 12400.0, 0.085),
            ("IAM-KMS-ENCRYPT", "Key Management Service Cryptographic Key Access", 450.0, 0.03)
        ]
    },
    {
        "name": "Siemens Industrial Automation AG",
        "address": "Werner-von-Siemens-Strasse 1, 80333 Munich, Germany",
        "tax_id": "DE-VAT-129274202",
        "currency": "EUR",
        "terms": "Net 60",
        "item_pool": [
            ("PLC-S7-1500", "SIMATIC S7-1500 Modular Programmable Logic Controller", 4.0, 1850.00),
            ("DRIVE-SINAMICS", "Sinamics G120 Variable Frequency Inverter Drive 15kW", 6.0, 740.00),
            ("HMI-KTP-900", "SIMATIC HMI Comfort Panel 9-Inch Touchscreen", 3.0, 620.00),
            ("SENSOR-VIB-IEPE", "Industrial Triaxial Piezoelectric Vibration Sensor", 16.0, 145.00),
            ("CABLE-PROFINET", "Shielded Industrial Ethernet Cat6A Cable Reel 500m", 2.0, 310.00)
        ]
    },
    {
        "name": "Dell Technologies Global B.V.",
        "address": "One Dell Way, Round Rock, TX 78682, USA",
        "tax_id": "US-EIN-74-2487834",
        "currency": "USD",
        "terms": "Net 30",
        "item_pool": [
            ("POWEREDGE-R750", "Dell PowerEdge R750 2U Rackmount Server 128GB RAM", 2.0, 4850.00),
            ("OPTIPLEX-7090", "Dell OptiPlex 7090 Micro Desktop Core i7 32GB", 8.0, 890.00),
            ("ULTRASHARP-U27", "Dell UltraSharp 27 4K USB-C Hub Monitor", 12.0, 410.00),
            ("SAN-ME5024", "PowerVault ME5024 SAS Direct Attached Storage Array", 1.0, 7200.00),
            ("PROSUPPORT-3YR", "Dell ProSupport Plus 24x7 Mission Critical SLA (3 Yrs)", 10.0, 180.00)
        ]
    },
    {
        "name": "Maersk Ocean Freight & Logistics A/S",
        "address": "Esplanaden 50, 1098 Copenhagen K, Denmark",
        "tax_id": "DK-CVR-22756214",
        "currency": "USD",
        "terms": "Due Upon Receipt",
        "item_pool": [
            ("FCL-40HC-FREIGHT", "Ocean Freight Standard 40ft High Cube Container Rotterdam-Dar", 2.0, 3450.00),
            ("BAF-FUEL-SURCHARGE", "Bunker Adjustment Factor (BAF) Environmental Compliance", 2.0, 420.00),
            ("THC-DEST-TERMINAL", "Terminal Handling Charges (THC) Port of Dar es Salaam", 2.0, 280.00),
            ("CUSTOMS-CLEARANCE", "Automated Manifest System & TANCIS Import Documentation", 1.0, 350.00),
            ("PORT-STORAGE-DEMUR", "Port Container Yard Demurrage & Storage (Tier 1 Buffer)", 3.0, 75.00)
        ]
    },
    {
        "name": "Fastenal Industrial Supply Co.",
        "address": "2001 Theurer Blvd, Winona, MN 55987, USA",
        "tax_id": "US-EIN-41-0948415",
        "currency": "USD",
        "terms": "Net 30",
        "item_pool": [
            ("BOLT-GRADE8-HEX", "Grade 8 High-Strength Hex Cap Screws 1/2-13 (Box of 100)", 15.0, 48.50),
            ("SAFETY-GLOVE-CUT5", "ANSI Cut Level A5 Nitrile Coated Work Gloves (Pack of 12)", 20.0, 32.00),
            ("DRILL-COBALT-SET", "Heavy Duty M42 Cobalt Jobber Length Drill Bit Set 29-Pc", 4.0, 115.00),
            ("LUBE-SYNTH-GREASE", "High Temperature Synthetic Bearing Grease 14oz Cartridge", 24.0, 14.50),
            ("LOCKTITE-THREAD-242", "Loctite 242 Medium Strength Threadlocker 50ml Bottle", 10.0, 28.00)
        ]
    }
]

def generate_invoice_corpus(num_invoices=150, seed=42):
    random.seed(seed)
    os.makedirs(CORPUS_DIR, exist_ok=True)

    base_date = datetime(2025, 6, 1)
    invoice_registry = []

    for i in range(1, num_invoices + 1):
        vendor = random.choice(VENDORS)
        inv_number = f"INV-{20250000 + i}"
        po_number = f"PO-{88000 + (i % 80)}" if random.random() > 0.08 else "N/A"
        inv_date = base_date + timedelta(days=random.randint(0, 90))
        due_date = inv_date + timedelta(days=30 if "30" in vendor["terms"] else (60 if "60" in vendor["terms"] else 0))

        # Select 2 to 5 items from vendor pool
        num_items = random.randint(2, min(5, len(vendor["item_pool"])))
        selected_items = random.sample(vendor["item_pool"], num_items)

        line_items = []
        subtotal = 0.0

        for sku, desc, base_qty, base_price in selected_items:
            # Vary quantity slightly
            qty = max(1.0, round(base_qty * random.uniform(0.7, 1.4), 1 if base_qty < 10 else 0))
            if qty.is_integer():
                qty = int(qty)
            price = round(base_price * random.uniform(0.95, 1.05), 2)
            line_total = round(qty * price, 2)
            subtotal += line_total

            line_items.append({
                "sku": sku,
                "description": desc,
                "quantity": qty,
                "unit_price": price,
                "line_total": line_total
            })

        subtotal = round(subtotal, 2)
        tax_rate = 0.18 if vendor["currency"] == "EUR" else 0.085
        tax_amount = round(subtotal * tax_rate, 2)
        shipping_amount = round(random.choice([0.0, 25.0, 50.0, 120.0, 250.0]), 2)
        discount_amount = round(subtotal * 0.05, 2) if random.random() < 0.20 else 0.0
        
        grand_total = round(subtotal - discount_amount + tax_amount + shipping_amount, 2)

        # Inject Deliberate Real-World Anomalies (approx 10% rate for error taxonomy verification)
        has_anomaly = False
        anomaly_type = "NONE"

        rand_val = random.random()
        if rand_val < 0.03:
            # Math sum mismatch
            grand_total = round(grand_total + random.choice([15.0, -25.0, 100.0]), 2)
            has_anomaly = True
            anomaly_type = "ARITHMETIC_TOTAL_MISMATCH"
        elif rand_val < 0.06:
            # Missing PO Number
            po_number = "MISSING_PO"
            has_anomaly = True
            anomaly_type = "MISSING_PURCHASE_ORDER"
        elif rand_val < 0.08:
            # Missing tax ID in text
            has_anomaly = True
            anomaly_type = "UNREGISTERED_TAX_IDENTIFIER"

        # Format Invoice Text Document
        currency_sym = "$" if vendor["currency"] == "USD" else ("€" if vendor["currency"] == "EUR" else "£")
        
        doc_lines = [
            f"================================================================================",
            f"                             COMMERCIAL INVOICE",
            f"================================================================================",
            f"SUPPLIER: {vendor['name']}",
            f"ADDRESS:  {vendor['address']}",
            f"TAX ID:   {vendor['tax_id'] if anomaly_type != 'UNREGISTERED_TAX_IDENTIFIER' else 'NOT PROVIDED'}",
            f"--------------------------------------------------------------------------------",
            f"BILL TO:  Acme Global Industries LLC",
            f"ADDRESS:  100 Industrial Parkway, Chicago, IL 60601, USA",
            f"--------------------------------------------------------------------------------",
            f"INVOICE NUMBER: {inv_number}            DATE:     {inv_date.strftime('%Y-%m-%d')}",
            f"PURCHASE ORDER: {po_number}            DUE DATE: {due_date.strftime('%Y-%m-%d')}",
            f"PAYMENT TERMS:  {vendor['terms']}                 CURRENCY: {vendor['currency']}",
            f"================================================================================",
            f"{'ITEM / SKU':<18} {'DESCRIPTION':<34} {'QTY':>6} {'UNIT RATE':>10} {'AMOUNT':>10}",
            f"--------------------------------------------------------------------------------"
        ]

        for item in line_items:
            qty_str = f"{item['quantity']}"
            price_str = f"{currency_sym}{item['unit_price']:,.2f}"
            tot_str = f"{currency_sym}{item['line_total']:,.2f}"
            doc_lines.append(f"{item['sku']:<18} {item['description'][:34]:<34} {qty_str:>6} {price_str:>10} {tot_str:>10}")

        doc_lines.extend([
            f"--------------------------------------------------------------------------------",
            f"{'SUBTOTAL:':<60} {currency_sym}{subtotal:>15,.2f}",
            f"{'DISCOUNT:':<60} -{currency_sym}{discount_amount:>14,.2f}",
            f"{f'TAX / VAT ({(tax_rate*100):.1f}%):':<60} {currency_sym}{tax_amount:>15,.2f}",
            f"{'SHIPPING & FREIGHT:':<60} {currency_sym}{shipping_amount:>15,.2f}",
            f"================================================================================",
            f"{'TOTAL DUE:':<60} {currency_sym}{grand_total:>15,.2f}",
            f"================================================================================",
            f"Remittance Instructions: Please remit payment via ACH/Wire referencing {inv_number}.",
            f"Bank: Global Commercial Banking | IBAN/Routing: US99COMM88371900281"
        ])

        invoice_text = "\n".join(doc_lines)
        file_path = os.path.join(CORPUS_DIR, f"{inv_number}.txt")
        with open(file_path, mode="w", encoding="utf-8") as f:
            f.write(invoice_text)

        invoice_registry.append({
            "invoice_number": inv_number,
            "filename": f"{inv_number}.txt",
            "vendor_name": vendor["name"],
            "invoice_date": inv_date.strftime("%Y-%m-%d"),
            "due_date": due_date.strftime("%Y-%m-%d"),
            "po_number": po_number,
            "currency": vendor["currency"],
            "line_item_count": len(line_items),
            "subtotal": subtotal,
            "discount": discount_amount,
            "tax": tax_amount,
            "shipping": shipping_amount,
            "grand_total": grand_total,
            "is_anomaly": has_anomaly,
            "anomaly_type": anomaly_type,
            "line_items": line_items
        })

    registry_path = os.path.join(WORKSPACE_DIR, "data", "ground_truth_registry.json")
    with open(registry_path, mode="w", encoding="utf-8") as f:
        json.dump(invoice_registry, f, indent=2)

    print(f"Generated {len(invoice_registry)} invoice documents in: {CORPUS_DIR}")
    print(f"Ground-truth audit registry saved at: {registry_path}")

if __name__ == "__main__":
    generate_invoice_corpus(150)
