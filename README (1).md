# Bumblebeat Sentinel — Non-Acoustic (Streamlit)

A Streamlit app that computes a **0–100 heart-wellness trend score** from:
- VO₂ Max
- Resting Heart Rate
- HRV (RMSSD)
- Systolic / Diastolic Blood Pressure
- Weekly Activity Minutes

It also renders a **12-cell honeycomb** based on the score.

> **Disclaimer:** Not a medical device. For general wellness only.

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

Open the URL Streamlit prints (usually http://localhost:8501).

## How the score works
- Higher is better: VO₂ Max, HRV, Activity Minutes  
- Lower is better: Resting HR, Systolic BP, Diastolic BP  
- Each metric contributes via normalized change vs baseline (clamped to [-1, +1]).
- Weighted sum is centered at **50** and clamped to **0–100**.

## Notes
- All computation is local; no external APIs.
- You can adjust baseline/current values in the UI.
- This app intentionally uses general-wellness framing and avoids any disease claims.
