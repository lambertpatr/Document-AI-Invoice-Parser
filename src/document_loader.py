"""
Module: Document Loader & Layout Preprocessor
============================================
Ingests raw invoice text and OCR character streams, performing structural
zoning into Header, Metadata, Tabular Grid, and Summary/Footer zones.
"""

import os
from typing import Dict, List, Any

class DocumentLoader:
    def __init__(self, corpus_dir: str):
        self.corpus_dir = corpus_dir

    def list_documents(self) -> List[str]:
        if not os.path.exists(self.corpus_dir):
            return []
        files = [f for f in os.listdir(self.corpus_dir) if f.endswith(".txt")]
        files.sort()
        return files

    def load_document(self, filename: str) -> Dict[str, Any]:
        filepath = os.path.join(self.corpus_dir, filename)
        with open(filepath, mode="r", encoding="utf-8") as f:
            raw_text = f.read()

        lines = raw_text.splitlines()
        
        # Structural layout segmentation
        header_lines = []
        table_lines = []
        summary_lines = []
        footer_lines = []

        zone = "HEADER"
        for line in lines:
            line_str = line.strip()
            if "ITEM / SKU" in line or "ITEM" in line and "DESCRIPTION" in line:
                zone = "TABLE"
                continue
            elif "SUBTOTAL:" in line:
                zone = "SUMMARY"
            elif "Remittance Instructions:" in line or "Bank:" in line:
                zone = "FOOTER"

            if zone == "HEADER":
                header_lines.append(line)
            elif zone == "TABLE":
                if not line_str.startswith("----") and not line_str.startswith("====") and line_str:
                    table_lines.append(line)
            elif zone == "SUMMARY":
                summary_lines.append(line)
            elif zone == "FOOTER":
                footer_lines.append(line)

        return {
            "filename": filename,
            "filepath": filepath,
            "raw_text": raw_text,
            "header_section": "\n".join(header_lines),
            "table_section": "\n".join(table_lines),
            "summary_section": "\n".join(summary_lines),
            "footer_section": "\n".join(footer_lines),
            "line_count": len(lines),
            "character_count": len(raw_text)
        }
