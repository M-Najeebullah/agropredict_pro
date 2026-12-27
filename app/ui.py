"""Shared pieces of the interface: loading, names, colours and the chart style."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src import predict
from src.config import LABELS, RESULTS_DIR

AUTHOR = "Abdullah Wasim"
GITHUB = "https://github.com/abdullahwasimbutt-sudo/agropredict-pytorch"
DATASET = "https://www.kaggle.com/datasets/atharvaingle/crop-recommendation-dataset"

# The dark palette. The same values are in field/*.css, assets/style.css and .streamlit/config.toml.
INK, SOFT, ACCENT = "#EEF4F2", "#AFC3C8", "#FFC845"      # text, secondary text, the network and actions
PAGE, PANEL, RULE = "#0E1A20", "#16262E", "#2B414C"      # surfaces and lines
LEAF, SKY, GREY, RED, DIM = "#8BDB6B", "#6EC7F2", "#93A5AB", "#FF8466", "#5E747D"
NET, FILL, SKIP = "CropNet (PyTorch)", "Naive Bayes, gaps filled with the median", "Naive Bayes that skips missing values"
MODEL_COLORS = {NET: ACCENT, FILL: GREY, SKIP: SKY}
MODEL_SHORT = {NET: "CropNet", FILL: "Naive Bayes, gaps filled", SKIP: "Naive Bayes, gaps skipped"}

NAMES = {"kidneybeans": "Kidney beans", "mungbean": "Mung bean", "mothbeans": "Moth beans",
         "pigeonpeas": "Pigeon peas", "blackgram": "Black gram"}
CROP_COLORS = {
    "apple": "#EF4B3C", "banana": "#FFE24D", "blackgram": "#6F78A0", "chickpea": "#D9B27A", "coconut": "#A8765A",
    "coffee": "#A5443C", "cotton": "#F2F1EA", "grapes": "#9A63D6", "jute": "#7DBB5B", "kidneybeans": "#C0563F",
    "lentil": "#EC8F52", "maize": "#FFD23F", "mango": "#FFB52E", "mothbeans": "#A9744F", "mungbean": "#55B878",
    "muskmelon": "#F0BC78", "orange": "#FF8A1E", "papaya": "#FF9B7A", "pigeonpeas": "#A8C957", "pomegranate": "#E0457F",
    "rice": "#E3D27A", "watermelon": "#2FA36B"}


def nice(crop: str) -> str:
    return NAMES.get(crop, crop.capitalize())


def with_unit(feature: str, value: float) -> str:
    unit = LABELS[feature][1]
    number = f"{value:.1f}" if feature in ("ph", "temperature") else f"{value:.0f}"
    return number + ("%" if unit == "%" else f" {unit}" if unit else "")


# ------------------------------------------------------------------ loading (cached)
@st.cache_resource(show_spinner="Loading the model")
def model():
    return predict.load_model()


@st.cache_data(show_spinner=False)
def ranges() -> pd.DataFrame:
    return predict.load_ranges()


@st.cache_data(show_spinner=False)
def summary() -> dict:
    return json.loads((RESULTS_DIR / "summary.json").read_text(encoding="utf-8"))


@st.cache_data(show_spinner=False)
def table(name: str, **kw) -> pd.DataFrame:
    return pd.read_csv(RESULTS_DIR / name, **kw)


def css():
    st.html(f"<style>{(Path(__file__).parent / 'assets' / 'style.css').read_text(encoding='utf-8')}</style>")


# ------------------------------------------------------------------ charts
def chart(fig: go.Figure, height: int = 380, **kw):
    fig.update_layout(height=height, margin=dict(l=8, r=8, t=16, b=8), paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(0,0,0,0)", font=dict(family="Atkinson, sans-serif", size=14, color=INK),
                      hoverlabel=dict(bgcolor=PANEL, bordercolor=RULE, font=dict(color=INK, family="Atkinson")),
                      legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0))
    fig.update_layout(**kw)
    fig.update_xaxes(title_font_size=14, gridcolor="#22343D", linecolor=RULE, zeroline=False, automargin=True)
    fig.update_yaxes(title_font_size=14, title_standoff=12, gridcolor="#22343D", linecolor=RULE, zeroline=False, automargin=True)
    st.plotly_chart(fig, width="stretch", theme=None, config={"displayModeBar": False})


def footer():
    st.html(f'<div class="foot">Built by {AUTHOR} with PyTorch, Optuna, MLflow and Streamlit. '
            f'<a href="{GITHUB}">Code</a>, <a href="{DATASET}">dataset</a>.</div>')
