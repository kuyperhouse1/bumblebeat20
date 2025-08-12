import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

# -----------------------------
# Bumblebeat Sentinel (Streamlit)
# Non-acoustic, wellness-only
# -----------------------------

st.set_page_config(page_title="Bumblebeat Sentinel (Non-Acoustic)", page_icon="💚")

# ---- Scoring configuration ----
WEIGHTS = {
    "VO2_MAX": 0.25,
    "RHR":     0.20,
    "HRV":     0.20,
    "SBP":     0.15,
    "DBP":     0.10,
    "ACT_MIN": 0.10,
}
HIGHER_IS_BETTER = {
    "VO2_MAX": True,
    "RHR":     False,
    "HRV":     True,
    "SBP":     False,
    "DBP":     False,
    "ACT_MIN": True,
}
LABELS = {
    "VO2_MAX": ("VO₂ Max", "ml/kg/min", 10.0, 80.0),
    "RHR":     ("Resting HR", "bpm",     30.0, 120.0),
    "HRV":     ("HRV (RMSSD)", "ms",      5.0, 200.0),
    "SBP":     ("Systolic BP", "mmHg",   80.0, 220.0),
    "DBP":     ("Diastolic BP","mmHg",   40.0, 140.0),
    "ACT_MIN": ("Activity Minutes (wk)","min",0.0, 10000.0),
}

def clamp(x: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, x))

def normalized_change(baseline: float | None, current: float | None, higher_is_better: bool) -> float:
    if baseline is None or baseline <= 0 or current is None:
        return 0.0
    raw = (current - baseline) / baseline if higher_is_better else (baseline - current) / baseline
    return clamp(raw, -1.0, 1.0)

def sentinel_score(baseline: dict, current: dict) -> float:
    used = []
    weight_sum = 0.0
    for k, w in WEIGHTS.items():
        b = baseline.get(k)
        c = current.get(k)
        n = normalized_change(b, c, HIGHER_IS_BETTER[k])
        if b is not None and c is not None:
            used.append((w, n))
            weight_sum += w
    if weight_sum == 0.0:
        return 50.0  # neutral when nothing to compare
    weighted_delta = 100.0 * sum((w / weight_sum) * n for (w, n) in used)
    return clamp(50.0 + weighted_delta, 0.0, 100.0)

# ---- UI ----
st.title("Bumblebeat Sentinel — Non-Acoustic")
st.caption("Personal heart-wellness trend from everyday metrics. **Not a medical device. For general wellness only.**")

# Defaults (you can change these in the UI)
defaults_baseline = {"VO2_MAX":35, "RHR":72, "HRV":40, "SBP":130, "DBP":85, "ACT_MIN":150}
defaults_current  = {"VO2_MAX":38, "RHR":68, "HRV":45, "SBP":125, "DBP":80, "ACT_MIN":200}

colL, colR = st.columns(2)

with colL:
    st.subheader("Baseline (your personal starting point)")
    baseline = {}
    for k, (label, unit, lo, hi) in LABELS.items():
        baseline[k] = st.number_input(
            f"{label} ({unit})",
            min_value=float(lo), max_value=float(hi),
            value=float(defaults_baseline[k]), step=1.0, key=f"b_{k}"
        )

with colR:
    st.subheader("Current Week")
    current = {}
    for k, (label, unit, lo, hi) in LABELS.items():
        current[k] = st.number_input(
            f"{label} ({unit})",
            min_value=float(lo), max_value=float(hi),
            value=float(defaults_current[k]), step=1.0, key=f"c_{k}"
        )

score = sentinel_score(baseline, current)
st.metric("Sentinel Score (0–100)", f"{score:.1f}")

# ---- Honeycomb visualization (12 cells) ----
def hexagon(cx: float, cy: float, r: float) -> np.ndarray:
    pts = []
    for i in range(6):
        a = np.pi/3 * i + np.pi/6
        pts.append((cx + r*np.cos(a), cy + r*np.sin(a)))
    return np.array(pts)

def draw_honeycomb(filled_cells: int):
    fig, ax = plt.subplots(figsize=(5, 4.4))  # one chart, no specific colors
    rows = [3, 4, 5]  # 12 cells total
    R = 1.0
    XGAP = R * 1.8
    YGAP = R * 1.55
    idx = 0
    for row, count in enumerate(rows):
        y = row * YGAP
        offset = XGAP * (1.35 if row == 0 else 0.95 if row == 1 else 0.55)
        for _ in range(count):
            x = offset + _ * XGAP
            poly = hexagon(x, y, R)
            filled = idx < filled_cells
            ax.fill(poly[:,0], poly[:,1], alpha=0.9 if filled else 0.1)
            ax.plot(poly[:,0], poly[:,1], linewidth=1.2 if filled else 1.0)
            idx += 1
    ax.set_aspect("equal")
    ax.axis("off")
    return fig

cells = int(round((score / 100.0) * 12))
cells = clamp(cells, 0, 12)

st.subheader("Honeycomb")
st.pyplot(draw_honeycomb(cells))

st.caption("Tips: Use weekly medians for VO₂ Max, RHR, HRV; mean of 2+ days for BP; weekly sum for activity.")
