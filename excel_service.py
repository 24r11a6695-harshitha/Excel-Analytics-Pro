import pandas as pd
import numpy as np
import io

def sanitize_value(val):
    """Safely convert Pandas/NumPy types to standard JSON-serializable Python types."""
    if pd.isna(val) or val is None:
        return ""
    if isinstance(val, (np.integer, int)):
        return int(val)
    if isinstance(val, (np.floating, float)):
        return round(float(val), 2)
    return str(val)

def process_excel_file(file_storage, sort_by=None, sort_order="desc"):
    filename = file_storage.filename.lower()
    
    try:
        file_bytes = io.BytesIO(file_storage.read())

        # Load complete dataframe based on file type
        if filename.endswith('.csv'):
            df = pd.read_csv(file_bytes)
        elif filename.endswith('.xlsx'):
            df = pd.read_excel(file_bytes, engine='openpyxl')
        elif filename.endswith('.xls'):
            try:
                df = pd.read_excel(file_bytes, engine='xlrd')
            except Exception:
                file_bytes.seek(0)
                html_tables = pd.read_html(file_bytes)
                if html_tables:
                    df = html_tables[0]
                else:
                    return None, "Failed to parse .xls file. Ensure 'xlrd' is installed."
        else:
            return None, "Unsupported file format. Please upload CSV, XLSX, or XLS."

        if df is None or df.empty:
            return None, "Uploaded spreadsheet is empty."

        df = df.fillna("")

        # Complete dataset dimensions
        row_count, col_count = df.shape
        columns = [str(col) for col in df.columns]

        # Sort the entire dataset if requested
        if sort_by and sort_by in df.columns:
            is_ascending = (sort_order.lower() == "asc")
            try:
                df[sort_by] = pd.to_numeric(df[sort_by], errors='ignore')
            except Exception:
                pass
            df = df.sort_values(by=sort_by, ascending=is_ascending)

        # Extract top 15 records for data preview
        raw_preview = df.head(15).to_dict(orient="records")
        preview_data = [
            {str(k): sanitize_value(v) for k, v in row.items()}
            for row in raw_preview
        ]

        # Calculate numerical statistics across ALL rows
        numeric_df = df.select_dtypes(include=['number'])
        stats = {}
        if not numeric_df.empty:
            for col in numeric_df.columns:
                stats[str(col)] = {
                    "mean": sanitize_value(numeric_df[col].mean()),
                    "min": sanitize_value(numeric_df[col].min()),
                    "max": sanitize_value(numeric_df[col].max()),
                    "sum": sanitize_value(numeric_df[col].sum())
                }

        # Prepare chart dataset (aggregates top 10 categories)
        chart_data = {}
        cat_cols = df.select_dtypes(include=['object', 'category']).columns
        num_cols = numeric_df.columns

        if len(cat_cols) > 0 and len(num_cols) > 0:
            cat_col = cat_cols[0]
            num_col = num_cols[0]
            grouped = df.groupby(cat_col, as_index=False)[num_col].sum()
            grouped = grouped.sort_values(by=num_col, ascending=False).head(10)
            chart_data = {
                "label": f"Top 10 {num_col} by {cat_col}",
                "labels": [str(x) for x in grouped[cat_col]],
                "values": [sanitize_value(v) for v in grouped[num_col]]
            }
        elif len(num_cols) >= 2:
            chart_data = {
                "label": f"{num_cols[1]} vs {num_cols[0]} (Top 10 Records)",
                "labels": [str(x) for x in df[num_cols[0]].head(10)],
                "values": [sanitize_value(v) for v in df[num_cols[1]].head(10)]
            }

        return {
            "row_count": int(row_count),
            "col_count": int(col_count),
            "columns": columns,
            "preview_data": preview_data,
            "stats": stats,
            "chart_data": chart_data
        }, None

    except Exception as e:
        print(f"Pandas Processing Exception: {e}")
        return None, f"Spreadsheet processing error: {str(e)}"