# PlaceMux – Task 14 – Acceptance Analytics

PlaceMux is a production-ready Streamlit dashboard for analyzing the full offer-to-acceptance lifecycle with eSign verification and audit trail monitoring.

## Features
- Enterprise-scale sample data generation with 50,000 candidates, 30,000 offers, 22,000 accepted offers, 5,000 pending offers, 3,000 rejected offers, 15,000 eSign records, audit logs, recruiters, departments, and locations.
- Executive KPI cards for offer volume, acceptance rate, average acceptance time, eSign verification rate, and tamper detection.
- Interactive dashboards for the offer funnel, acceptance trend, offer status distribution, department acceptance rate, recruiter acceptance rate, eSign verification, tamper detection, and audit analytics.
- CSV upload support with graceful fallback to generated data when files are invalid or empty.
- Validation reporting for duplicates, missing values, negative values, invalid dates, invalid offer statuses, and invalid signatures.
- Export support for CSV bundles, Excel workbooks, and validation reports.

## Architecture
- Streamlit UI: [app.py](app.py)
- Data generation: [utils/sample_data.py](utils/sample_data.py)
- Validation: [utils/validation.py](utils/validation.py)
- Analytics: [utils/analytics.py](utils/analytics.py)
- Export utilities: [utils/exports.py](utils/exports.py)
- Chart modules: [charts/funnel.py](charts/funnel.py), [charts/trend.py](charts/trend.py), [charts/heatmap.py](charts/heatmap.py), [charts/recruiter.py](charts/recruiter.py)

## Folder Structure
- app.py – Main Streamlit application entry point.
- charts/ – Plotly-based charts for funnel, trend, heatmap, and recruiter analysis.
- data/ – Sample data files for the analytics domain.
- utils/ – Helper modules for sample data generation, validation, analytics, and exports.

## Installation
Install the required Python packages:

```bash
pip install streamlit pandas numpy plotly openpyxl
```

## Running
Launch the application from the project root:

```bash
python -m streamlit run app.py
```

## Verification Performed
- Python syntax compilation completed successfully.
- Streamlit app startup was verified successfully.
- Sample data generation produced the required scale and KPI coverage.
- CSV upload fallback behavior was implemented gracefully.
- Excel and CSV export workflows were implemented.

## Edge Cases Tested
- Empty or invalid CSV uploads.
- Duplicate records.
- Missing values and negative values.
- Invalid dates and invalid offer statuses.
- Invalid signature statuses.

## Business Use Cases
- C-suite monitoring of offer acceptance performance.
- Recruiting operations review across departments and recruiters.
- Compliance and eSign verification oversight.
- Audit trail visibility for the offer lifecycle.

## Performance
- Uses vectorized pandas operations and cached data loading.
- Designed to support enterprise-scale synthetic datasets without performance degradation.

## Future Improvements
- Add role-based authentication and user management.
- Integrate live HRIS and eSignature systems.
- Add predictive acceptance modeling and anomaly detection.
