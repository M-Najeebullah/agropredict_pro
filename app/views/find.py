"""The main page. The browser sends the readings, PyTorch answers, and the field is replanted."""
import numpy as np
import streamlit as st

from app import field as components
from app import ui
from src import predict
from src.config import FEATURES, LABELS

BOUNDS = {"nitrogen": (0, 140, 1), "phosphorus": (5, 145, 1), "potassium": (5, 205, 1), "ph": (3.5, 10.0, 0.1),
          "temperature": (8.0, 44.0, 0.1), "humidity": (14, 100, 1), "rainfall": (20, 300, 1)}
ORDER = ["temperature", "humidity", "rainfall", "nitrogen", "phosphorus", "potassium", "ph"]
GRID = {f: np.linspace(lo, hi, 48) for f, (lo, hi, _) in BOUNDS.items()}

EXAMPLES = {
    "Weather only": dict(temperature=24.0, humidity=91, rainfall=108),
    "Full soil test": dict(nitrogen=118, phosphorus=46, potassium=20, ph=6.8, temperature=24.0, humidity=80, rainfall=80),
    "Rice or jute?": dict(nitrogen=80, phosphorus=47, potassium=40, ph=6.8, temperature=24.5, humidity=82, rainfall=192),
    "Dry season": dict(temperature=25.0, humidity=55, rainfall=95),
}


def in_words(f: str) -> str:
    return "soil pH" if f == "ph" else LABELS[f][0].lower()


def plants_for(ranked) -> list[tuple[str, int]]:
    """Share 100 plants among the crops by probability (largest remainder, so they add up to 100)."""
    raw = np.array([p for _, p in ranked]) * 100
    n = np.floor(raw).astype(int)
    n[np.argsort(-(raw - n))[:100 - n.sum()]] += 1
    return [(crop, int(k)) for (crop, _), k in zip(ranked, n) if k]


def headline(ranked) -> str:
    """Name one crop only when the model is sure. Otherwise name every crop still in the running."""
    if ranked[0][1] >= 0.9:
        return ui.nice(ranked[0][0])
    names = [ui.nice(c) for c, p in ranked[:3] if p >= 0.1]
    names = names[:1] + [n.lower() for n in names[1:]]
    if len(names) == 1:
        return f"Probably {names[0].lower()}"
    return ", ".join(names[:-1]) + " or " + names[-1]


def sentence(ranked, plants, missing: int) -> str:
    (top, p), name = ranked[0], ui.nice(ranked[0][0])
    if p >= 0.9:
        text = f"Clear match: about {plants[0][1]} of 100 fields with these readings are {name.lower()}."
        return text + (f" {missing} missing, but the answer is already clear." if missing else "")
    lead = "Close call." if p >= 0.6 else "Not enough readings to decide." if missing else "Too close to decide."
    return f"{lead} {name} leads at {p:.0%}."


def colour_runs(crops: list[str]) -> list[list]:
    """Neighbouring values with the same leading crop become one stretch of colour: [colour, from %, to %]."""
    runs, step = [], 100 / len(crops)
    for i, crop in enumerate(crops):
        colour = ui.CROP_COLORS[crop]
        if runs and runs[-1][0] == colour:
            runs[-1][2] = round((i + 1) * step, 1)
        else:
            runs.append([colour, round(i * step, 1), round((i + 1) * step, 1)])
    return runs


def answer(readings: dict) -> dict:
    """Everything the page shows for one set of readings."""
    net, classes = ui.model()
    known = [f for f in FEATURES if readings.get(f) is not None]
    tracks = {f: colour_runs(c) for f, c in predict.leaders(net, classes, readings, GRID).items()}
    if not known:
        return dict(headline="Waiting for a reading", say="Move any slider to begin.", warn="", shares=[], next=[],
                    hint="Start with any reading you have.", tracks=tracks)
    ranked = predict.rank(net, classes, readings)
    top, now = ranked[0]
    plants, missing = plants_for(ranked), len(FEATURES) - len(known)
    outside = [in_words(f) for f, ok in predict.inside_range(ui.ranges(), top, readings).items() if not ok]
    options = predict.measure_next(net, classes, ui.ranges(), readings)
    if not missing:
        hint, options = "All seven readings are in.", []
    elif now >= 0.97:
        hint, options = "The answer is already clear. Another test would add almost nothing.", []
    else:
        hint = f"The network is {now:.0%} sure now. Each button shows how sure it would be, on average, with that test."
    typical = ui.ranges().loc[(top, 0.5)]
    return dict(
        headline=headline(ranked), say=sentence(ranked, plants, missing), hint=hint, tracks=tracks,
        warn=f"Outside the range recorded for {ui.nice(top).lower()}: {', '.join(outside)}. Don't rely on the percentages." if outside else "",
        shares=[dict(crop=c, name=ui.nice(c), count=n) for c, n in plants],
        next=[dict(feature=f, name=in_words(f), after=a, typical=round(float(typical[f]), 1 if BOUNDS[f][2] < 1 else 0)) for f, a in options])


def remember():
    st.session_state["readings"] = dict(st.session_state["scene"]["field"])


@st.fragment
def live():
    readings = st.session_state.setdefault("readings", dict(EXAMPLES["Weather only"]))
    same = lambda e: all(e.get(f) == readings.get(f) for f in FEATURES)
    middle = ui.ranges().xs(0.5, level="quantile").median()
    components.scene(key="scene", on_field_change=remember, data=dict(
        answer(readings), field=readings, examples=EXAMPLES, example=next((n for n, e in EXAMPLES.items() if same(e)), None),
        features={f: dict(name=LABELS[f][0], unit=LABELS[f][1], min=BOUNDS[f][0], max=BOUNDS[f][1], step=BOUNDS[f][2],
                          start=round(float(middle[f]), 1 if BOUNDS[f][2] < 1 else 0)) for f in ORDER}))


def render():
    live()
