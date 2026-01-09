
from decimal import Decimal, InvalidOperation
import re

def compare_metrics(source_data, target_data):
    """
    Compare source vs target metrics with robust normalization.

    - Numbers are normalized by stripping thousands separators, spaces/NBSP,
      currency symbols, and handling parentheses for negatives and percent.
    - Strings are compared after trimming and collapsing separators/spaces.
    - Returns: (results, pass_count, fail_count, overall_status)
    """
    # Remove commas, normal spaces, non-breaking spaces
    _SEP_RE = re.compile(r"[,\s\u00A0]")

    def _to_number(val):
        """
        Convert common dashboard cell strings to Decimal.
        Returns (Decimal_value, True) if numeric; else (original, False).
        """
        if val is None:
            return None, False
        s = str(val).strip()

        # Parentheses negative: "(1,234)" -> "-1,234"
        if s.startswith("(") and s.endswith(")"):
            s = "-" + s[1:-1]

        # strip common currency symbols
        for sym in ("₹", "$", "€", "£"):
            s = s.replace(sym, "")

        # remove thousands separators / spaces / NBSP
        s = _SEP_RE.sub("", s)

        # percentage: "87.2%" -> Decimal("0.872")
        is_percent = s.endswith("%")
        if is_percent:
            s = s[:-1]

        if s == "":
            return None, False

        try:
            num = Decimal(s)
            if is_percent:
                num = (num / Decimal(100))
            return num, True
        except InvalidOperation:
            return val, False

    def _clean_str(s):
        """Trim and collapse separators for string equality."""
        if s is None:
            return ""
        return _SEP_RE.sub("", str(s).strip())

    results = []
    pass_count = 0
    fail_count = 0

    # (Optional) per-metric tolerance map; keep empty for exact equality.
    # Example: {"OTP %": Decimal("0.005")}  # 0.5% tolerance
    metric_tolerances = {}

    # Compare keys present in either source or target
    all_metrics = set(source_data.keys()) | set(target_data.keys())

    for metric in sorted(all_metrics):
        src_value = source_data.get(metric, "NA")
        tgt_value = target_data.get(metric, "NA")

        src_num, src_is_num = _to_number(src_value)
        tgt_num, tgt_is_num = _to_number(tgt_value)

        status = "Pass"
        # default tolerance is 0 (exact)
        tol = metric_tolerances.get(metric, Decimal("0"))

        if src_is_num and tgt_is_num:
            diff = abs((src_num or Decimal(0)) - (tgt_num or Decimal(0)))
            if diff > tol:
                status = "Fail"
        else:
            # String comparison after cleanup
            if _clean_str(src_value) != _clean_str(tgt_value):
                status = "Fail"

        if status == "Pass":
            pass_count += 1
        else:
            fail_count += 1

        results.append({
            "metric": metric,
            "source": src_value,
            "target": tgt_value,
            "status": status
            # (Optional) add "message": ... if you want detailed reason
        })

    overall_status = "PASS" if fail_count == 0 else "FAIL"
    return results, pass_count, fail_count, overall_status
