"""
exporter.py
Dataset exporter module for writing processed Indian State AI Policy data
into clean CSV, XLSX, and JSON formats.
"""

import os
import csv
import json
import pandas as pd

def export_datasets(processed_records, output_dir="data"):
    """
    Exports clean records to CSV, XLSX, and JSON formats.
    """
    os.makedirs(output_dir, exist_ok=True)
    
    # Enrich with sequential Record IDs
    for idx, rec in enumerate(processed_records, start=1):
        rec["record_id"] = f"IN_AIPOL_{idx:03d}"
        
        # Prepare secondary sources summary string for flat tabular exports
        other_srcs = rec.get("other_sources", [])
        sec_names = [s["source_name"] for s in other_srcs if s["source_name"] != rec.get("source_name")]
        rec["secondary_sources_summary"] = ", ".join(sec_names) if sec_names else "None (Single Source)"

    # Flattened DataFrame for CSV / XLSX
    table_rows = []
    for rec in processed_records:
        table_rows.append({
            "Record ID": rec["record_id"],
            "State": rec["state"],
            "Headline": rec["headline"],
            "Date": rec["date"],
            "Date Precision": rec.get("date_precision", "exact"),
            "Category": rec["category"],
            "Primary Source": rec["source_name"],
            "Source URL": rec["source_url"],
            "Summary": rec["summary"],
            "Collapsed Outlets Count": rec.get("collapsed_sources_count", 1),
            "Secondary Sources": rec.get("secondary_sources_summary", ""),
            "Dedup Group ID": rec.get("dedup_group_id", "")
        })

    df = pd.DataFrame(table_rows)

    # 1. Export CSV
    csv_path = os.path.join(output_dir, "ai_policy_indian_states.csv")
    df.to_csv(csv_path, index=False, encoding="utf-8-sig")
    print(f"Exported CSV to: {csv_path}")

    # 2. Export XLSX with customized column formatting
    xlsx_path = os.path.join(output_dir, "ai_policy_indian_states.xlsx")
    with pd.ExcelWriter(xlsx_path, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="AI Policy Activity", index=False)
        worksheet = writer.sheets["AI Policy Activity"]
        # Set column widths for readability
        for col in worksheet.columns:
            max_len = max(len(str(cell.value or '')) for cell in col)
            col_letter = col[0].column_letter
            worksheet.column_dimensions[col_letter].width = min(max(max_len + 3, 12), 60)
            
    print(f"Exported XLSX to: {xlsx_path}")

    # 3. Export JSON (with rich nested object structure for frontend)
    json_path = os.path.join(output_dir, "ai_policy_indian_states.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(processed_records, f, indent=2, ensure_ascii=False)
    print(f"Exported JSON to: {json_path}")

    return {
        "csv": csv_path,
        "xlsx": xlsx_path,
        "json": json_path,
        "count": len(processed_records)
    }

if __name__ == "__main__":
    sample = [{
        "state": "Telangana",
        "headline": "Sample Title",
        "date": "2024-09-05",
        "category": "Infrastructure & CoE",
        "source_name": "The Hindu",
        "source_url": "http://example.com",
        "summary": "Sample summary text",
        "collapsed_sources_count": 2,
        "other_sources": []
    }]
    export_datasets(sample)
