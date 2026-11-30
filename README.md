# Bendle Research Streamlit Dashboard

This dashboard combines two research datasets:

- Company-published EV myths and misconceptions across 10 automotive brands
- Ford EV historical reporting from 2011–2025, including retail sales, Model e metrics, targets, milestones, and source coverage

The datasets are presented as related research sections rather than merged row-by-row because they use different units of analysis and reporting periods.

## Dashboard sections

1. Research overview
2. EV myths
3. Ford trends
4. Targets and milestones
5. Methods and sources

## Run locally

Use Python 3.12 or another Python version currently supported by Streamlit Community Cloud.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run streamlit_app.py
```

On Windows, activate the environment with `.venv\Scripts\activate`.

## Deploy on Streamlit Community Cloud

1. Push this folder to a GitHub repository.
2. Sign in to [Streamlit Community Cloud](https://share.streamlit.io/).
3. Select **Create app** and choose the GitHub repository.
4. Set the entrypoint to `streamlit_app.py`.
5. Use Python 3.12 in Advanced settings.
6. Deploy the app.

No secrets are required. Keep the two Excel workbooks in the `data` directory so the deployed app can load them.

## Data interpretation notes

- The EV-myth dataset describes company messaging, not consumer belief.
- Company claims and responses are paraphrased.
- The four assessment groups in the dashboard are derived from the more specific labels in the workbook; original assessment wording is retained in the detail table.
- Ford's retail denominator changes from global retail in 2020–2023 to key-market retail in 2024–2025.
- Model e is a reportable segment, not a complete count of Ford EVs.
- Historical targets are not current guidance unless later reporting repeats them.
