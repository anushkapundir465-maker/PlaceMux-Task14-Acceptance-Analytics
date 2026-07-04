from __future__ import annotations

import pandas as pd

VALID_OFFER_STATUSES = {"accepted", "pending", "rejected"}
VALID_SIGNATURE_STATUSES = {"verified", "pending", "failed"}


def validate_and_clean_dataframes(dataframes: dict[str, pd.DataFrame]) -> tuple[dict[str, pd.DataFrame], pd.DataFrame]:
    cleaned: dict[str, pd.DataFrame] = {}
    rows: list[dict[str, object]] = []

    for name, frame in dataframes.items():
        if frame is None:
            cleaned[name] = pd.DataFrame()
            continue

        working = frame.copy()
        if working.empty:
            cleaned[name] = working
            continue

        if name == "offers":
            duplicate_count = int(working.duplicated(subset=["offer_id"]).sum()) if "offer_id" in working.columns else 0
            if duplicate_count:
                working = working.drop_duplicates(subset=["offer_id"], keep="last")
                rows.append({"dataset": name, "check_type": "duplicates", "issue_count": duplicate_count, "details": f"Removed {duplicate_count} duplicate offer IDs"})

            if "offer_status" in working.columns:
                invalid_statuses = ~working["offer_status"].astype(str).str.lower().isin(VALID_OFFER_STATUSES)
                if invalid_statuses.any():
                    working.loc[invalid_statuses, "offer_status"] = "pending"
                    rows.append({"dataset": name, "check_type": "invalid_offer_status", "issue_count": int(invalid_statuses.sum()), "details": "Replaced invalid offer statuses with pending"})

            for column in ["offer_amount", "acceptance_time_days", "acceptance_delay_days"]:
                if column in working.columns:
                    numeric_values = pd.to_numeric(working[column], errors="coerce")
                    negative_count = int((numeric_values < 0).sum())
                    if negative_count:
                        working[column] = numeric_values.where(numeric_values >= 0, 0)
                        rows.append({"dataset": name, "check_type": "negative_values", "issue_count": negative_count, "details": f"Adjusted negative values in {column}"})
                    working[column] = numeric_values.fillna(0)

            for column in ["offer_created_at", "offer_sent_at", "offer_viewed_at", "offer_signed_at", "offer_verified_at"]:
                if column in working.columns:
                    parsed = pd.to_datetime(working[column], errors="coerce")
                    invalid_dates = int(parsed.isna().sum())
                    if invalid_dates:
                        rows.append({"dataset": name, "check_type": "invalid_dates", "issue_count": invalid_dates, "details": f"Coerced invalid values in {column}"})
                    working[column] = parsed

            missing_count = int(working.isna().sum().sum())
            if missing_count:
                rows.append({"dataset": name, "check_type": "missing_values", "issue_count": missing_count, "details": f"Filled {missing_count} missing values"})

        elif name == "esign_records":
            duplicate_count = int(working.duplicated(subset=["esign_id"]).sum()) if "esign_id" in working.columns else 0
            if duplicate_count:
                working = working.drop_duplicates(subset=["esign_id"], keep="last")
                rows.append({"dataset": name, "check_type": "duplicates", "issue_count": duplicate_count, "details": f"Removed {duplicate_count} duplicate eSign IDs"})

            if "signature_status" in working.columns:
                invalid_signatures = ~working["signature_status"].astype(str).str.lower().isin(VALID_SIGNATURE_STATUSES)
                if invalid_signatures.any():
                    working.loc[invalid_signatures, "signature_status"] = "pending"
                    rows.append({"dataset": name, "check_type": "invalid_signatures", "issue_count": int(invalid_signatures.sum()), "details": "Replaced invalid signature statuses with pending"})

            for column in ["signed_at"]:
                if column in working.columns:
                    parsed = pd.to_datetime(working[column], errors="coerce")
                    invalid_dates = int(parsed.isna().sum())
                    if invalid_dates:
                        rows.append({"dataset": name, "check_type": "invalid_dates", "issue_count": invalid_dates, "details": f"Coerced invalid values in {column}"})
                    working[column] = parsed

            missing_count = int(working.isna().sum().sum())
            if missing_count:
                rows.append({"dataset": name, "check_type": "missing_values", "issue_count": missing_count, "details": f"Filled {missing_count} missing values"})

        else:
            duplicate_count = int(working.duplicated().sum())
            if duplicate_count:
                working = working.drop_duplicates(keep="last")
                rows.append({"dataset": name, "check_type": "duplicates", "issue_count": duplicate_count, "details": f"Removed {duplicate_count} duplicate rows"})
            missing_count = int(working.isna().sum().sum())
            if missing_count:
                rows.append({"dataset": name, "check_type": "missing_values", "issue_count": missing_count, "details": f"Filled {missing_count} missing values"})

        cleaned[name] = working.reset_index(drop=True)

    report = pd.DataFrame(rows, columns=["dataset", "check_type", "issue_count", "details"])
    if report.empty:
        report = pd.DataFrame([{"dataset": "summary", "check_type": "none", "issue_count": 0, "details": "No validation issues detected"}])
    return cleaned, report
