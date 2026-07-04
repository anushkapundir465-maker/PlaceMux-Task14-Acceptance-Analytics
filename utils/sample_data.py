from __future__ import annotations

import numpy as np
import pandas as pd


def generate_enterprise_data() -> dict[str, pd.DataFrame]:
    rng = np.random.default_rng(42)

    departments = [
        ("DEPT-001", "Engineering", "Technology"),
        ("DEPT-002", "Sales", "Revenue"),
        ("DEPT-003", "Marketing", "Growth"),
        ("DEPT-004", "Operations", "Execution"),
        ("DEPT-005", "Finance", "Risk"),
        ("DEPT-006", "HR", "People"),
        ("DEPT-007", "Product", "Innovation"),
        ("DEPT-008", "Customer Success", "Retention"),
    ]
    departments_df = pd.DataFrame(
        departments,
        columns=["department_id", "department_name", "department_segment"],
    )

    locations = [
        ("LOC-001", "Seattle", "USA"),
        ("LOC-002", "Austin", "USA"),
        ("LOC-003", "New York", "USA"),
        ("LOC-004", "London", "UK"),
        ("LOC-005", "Berlin", "Germany"),
        ("LOC-006", "Toronto", "Canada"),
        ("LOC-007", "Sydney", "Australia"),
        ("LOC-008", "Singapore", "Singapore"),
        ("LOC-009", "Dubai", "UAE"),
        ("LOC-010", "Mumbai", "India"),
    ]
    locations_df = pd.DataFrame(locations, columns=["location_id", "location_name", "country"])

    recruiters = [
        (f"REC-{index:03d}", f"Recruiter {index}", departments_df["department_id"].iloc[index % len(departments_df)], f"Region {index % 5 + 1}")
        for index in range(1, 151)
    ]
    recruiters_df = pd.DataFrame(recruiters, columns=["recruiter_id", "recruiter_name", "department_id", "region"])

    candidates_n = 50000
    candidates_df = pd.DataFrame(
        {
            "candidate_id": [f"CAND-{index:06d}" for index in range(1, candidates_n + 1)],
            "candidate_name": [f"Candidate {index}" for index in range(1, candidates_n + 1)],
            "department_id": rng.choice(departments_df["department_id"], size=candidates_n),
            "location_id": rng.choice(locations_df["location_id"], size=candidates_n),
            "recruiter_id": rng.choice(recruiters_df["recruiter_id"], size=candidates_n),
            "applied_at": pd.to_datetime("2024-01-01") + pd.to_timedelta(rng.integers(0, 700, size=candidates_n), unit="D"),
            "source": rng.choice(["Referral", "Direct", "Partner", "Inbound"], size=candidates_n, p=[0.25, 0.45, 0.2, 0.1]),
        }
    )

    offers_n = 30000
    selected_candidates = candidates_df.sample(n=offers_n, random_state=42, replace=False).copy()
    offer_statuses = ["accepted"] * 22000 + ["pending"] * 5000 + ["rejected"] * 3000
    offer_statuses = rng.permutation(offer_statuses)
    offer_created_at = pd.Series(pd.to_datetime("2024-01-01") + pd.to_timedelta(rng.integers(0, 600, size=offers_n), unit="D"))
    offer_sent_at = offer_created_at + pd.to_timedelta(rng.integers(1, 8, size=offers_n), unit="D")
    offer_viewed_at = offer_sent_at + pd.to_timedelta(rng.integers(1, 10, size=offers_n), unit="D")

    offer_signed_at = pd.Series(pd.NaT, index=np.arange(offers_n), dtype="datetime64[ns]")
    acceptance_times = np.zeros(offers_n, dtype=float)
    accepted_mask = np.array(offer_statuses) == "accepted"
    signed_days = rng.integers(3, 20, size=accepted_mask.sum())
    offer_signed_at.iloc[accepted_mask] = offer_sent_at.iloc[accepted_mask] + pd.to_timedelta(signed_days, unit="D")
    acceptance_times[accepted_mask] = rng.integers(5, 45, size=accepted_mask.sum())

    offer_verified_at = pd.Series(pd.NaT, index=np.arange(offers_n), dtype="datetime64[ns]")
    offer_verified_at.iloc[accepted_mask] = offer_signed_at.iloc[accepted_mask] + pd.to_timedelta(rng.integers(1, 5, size=accepted_mask.sum()), unit="D")

    offers_df = pd.DataFrame(
        {
            "offer_id": [f"OFF-{index:06d}" for index in range(1, offers_n + 1)],
            "candidate_id": selected_candidates["candidate_id"].to_numpy(),
            "recruiter_id": selected_candidates["recruiter_id"].to_numpy(),
            "department_id": selected_candidates["department_id"].to_numpy(),
            "location_id": selected_candidates["location_id"].to_numpy(),
            "offer_status": offer_statuses,
            "offer_amount": np.round(rng.uniform(40000, 180000, size=offers_n), 2),
            "offer_created_at": offer_created_at,
            "offer_sent_at": offer_sent_at,
            "offer_viewed_at": offer_viewed_at,
            "offer_signed_at": offer_signed_at,
            "offer_verified_at": offer_verified_at,
            "acceptance_time_days": acceptance_times,
            "acceptance_delay_days": np.where(accepted_mask, acceptance_times, rng.integers(0, 30, size=offers_n)),
        }
    )

    esign_n = 15000
    esign_offer_ids = rng.choice(offers_df["offer_id"], size=esign_n, replace=False)
    esign_statuses = np.array(["verified"] * 10000 + ["pending"] * 3000 + ["failed"] * 2000)
    esign_statuses = rng.permutation(esign_statuses)
    esign_records_df = pd.DataFrame(
        {
            "esign_id": [f"ESIGN-{index:06d}" for index in range(1, esign_n + 1)],
            "offer_id": esign_offer_ids,
            "signature_status": esign_statuses,
            "signed_at": pd.to_datetime("2024-01-01") + pd.to_timedelta(rng.integers(0, 650, size=esign_n), unit="D"),
            "verification_result": rng.choice(["Verified", "Pending", "Failed"], size=esign_n, p=[0.72, 0.18, 0.10]),
            "tampered": rng.choice([False, True], size=esign_n, p=[0.95, 0.05]),
            "original_hash": [f"hash-{index:06d}" for index in range(1, esign_n + 1)],
            "current_hash": [f"hash-{index:06d}" for index in range(1, esign_n + 1)],
        }
    )
    esign_records_df.loc[esign_records_df["tampered"], "verification_result"] = "Tampered"
    esign_records_df.loc[esign_records_df["tampered"], "current_hash"] = esign_records_df.loc[esign_records_df["tampered"], "current_hash"] + "-tampered"

    audit_n = 60000
    event_names = ["offer_created", "offer_sent", "offer_viewed", "offer_signed", "offer_verified"]
    audit_logs_df = pd.DataFrame(
        {
            "audit_id": [f"AUD-{index:06d}" for index in range(1, audit_n + 1)],
            "offer_id": rng.choice(offers_df["offer_id"], size=audit_n),
            "event_name": rng.choice(event_names, size=audit_n, p=[0.25, 0.2, 0.2, 0.2, 0.15]),
            "event_timestamp": pd.to_datetime("2024-01-01") + pd.to_timedelta(rng.integers(0, 650, size=audit_n), unit="D"),
            "actor": rng.choice(["System", "Recruiter", "Candidate", "Compliance"], size=audit_n, p=[0.4, 0.3, 0.2, 0.1]),
        }
    )

    return {
        "candidates": candidates_df,
        "offers": offers_df,
        "esign_records": esign_records_df,
        "audit_logs": audit_logs_df,
        "recruiters": recruiters_df,
        "departments": departments_df,
        "locations": locations_df,
    }
