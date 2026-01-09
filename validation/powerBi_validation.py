import pandas as pd

# ---- Mapping (function ke same file me rakhna) ----
mapping = {
    "Booking (Score)": "Booking experience",
    "Pre-Travel (Score)": "Pre-travel information experience",
    "Check-in (Score)": "Check-in experience",
    "Boarding (Score)": "Boarding experience",
    "On-Board (Score)": "On-board exp.",
    "Snacks": "Snacks and beverages",
    "On Arrival (Score)": "arrival experience"
}


def execute_validation(source_df, target_df):
    # --- Clean both DFS to avoid mismatch ---
    target_df['KPI_Name'] = (
        target_df['KPI_Name']
        .astype(str)
        .str.strip()
        .str.replace("\n", "")
        .str.replace("\t", "")
        .str.replace("–", "-")
        .str.lower()
    )

    source_df['Metric'] = (
        source_df['Metric']
        .astype(str)
        .str.strip()
        .str.replace("\n", "")
        .str.replace("\t", "")
        .str.lower()
    )

    results = []

    for target_kpi, source_kpi in mapping.items():

        # Clean mapping keys
        t_kpi_clean = target_kpi.strip().lower()
        s_kpi_clean = source_kpi.strip().lower()

        # -------- TARGET VALUE MATCH --------
        tvalue = target_df.loc[target_df['KPI_Name'] == t_kpi_clean, 'KPI_Value']

        if tvalue.empty:
            print(f"Target KPI not found: {target_kpi}")
            continue

        target_value = float(
            str(tvalue.values[0])
            .replace("%", "")
            .replace("₹", "")
            .replace("M", "")
        )

        # -------- SOURCE VALUE MATCH --------
        svalue = source_df.loc[source_df['Metric'] == s_kpi_clean, 'Value']

        if svalue.empty:
            print(f"Source KPI not found: {source_kpi}")
            continue

        source_value = float(svalue.values[0])

        # ---------- DIFFERENCE ----------
        diff = round(abs(source_value - target_value), 2)

        # ---------- PASS/FAIL ----------
        status = "PASS" if 0.00 <= diff < 0.1 else "FAIL"

        # ---------- APPEND RESULT ----------
        results.append({
            "Business Dashboard": source_kpi,
            "unify CX App": target_kpi,
            "Business Dashboard Value": source_value,
            "Unify CX  Value": target_value,
            "Difference": diff,
            "Status": status
        })

    return pd.DataFrame(results)