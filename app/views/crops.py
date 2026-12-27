"""The crop book, and all crops compared on one reading."""
import plotly.graph_objects as go
import streamlit as st

from app import field as components
from app import ui
from app.views.find import BOUNDS, ORDER
from src.config import FEATURES, LABELS

READ = {
    "nitrogen": "Cotton, coffee, banana and the melons want a lot. Most pulses and fruit need very little.",
    "phosphorus": "Apple and grapes stand far above everything else.",
    "potassium": "Apple and grapes again, at around 200. This one reading nearly identifies them.",
    "temperature": "The ranges overlap heavily, so temperature alone separates few crops.",
    "humidity": "Splits a dry group (chickpea, kidney beans) from the humid ones.",
    "ph": "Nearly every crop sits between 5.5 and 7.5, so pH tells the model least.",
    "rainfall": "Rice needs the most. It overlaps with jute between about 183 and 200 mm, which makes them the hardest pair to tell apart.",
}



def load_into_field(crop: str):
    """Fill all seven readings with the middle value of this crop and go to the main page."""
    middle = ui.ranges().loc[(crop, 0.5)]
    st.session_state["readings"] = {f: round(float(middle[f]), 1 if BOUNDS[f][2] < 1 else 0) for f in FEATURES}
    st.switch_page(st.session_state["home"])


def book():
    r, crops = ui.ranges(), []
    for crop in ui.summary()["classes"]:
        ranges = []
        for f in ORDER:
            lo, hi, _ = BOUNDS[f]
            low, high = r.at[(crop, 0.0), f], r.at[(crop, 1.0), f]
            ranges.append(dict(text=f"{ui.with_unit(f, low)} to {ui.with_unit(f, high)}",
                               **{"from": max(0, (low - lo) / (hi - lo) * 100), "to": min(100, (high - lo) / (hi - lo) * 100)}))
        crops.append(dict(crop=crop, name=ui.nice(crop), color=ui.CROP_COLORS[crop], ranges=ranges))
    result = components.book(key="book", data=dict(crops=crops, features=[LABELS[f][0] for f in ORDER], start="rice"),
                             on_chosen_change=lambda: None)
    if result.chosen:
        load_into_field(result.chosen)


def render():
    st.title("22 crops", anchor=False)
    st.write("Pick a crop to see the conditions it was recorded in.")
    book()
    st.subheader("Compare on one reading", anchor=False)
    f = st.segmented_control("Input", FEATURES, format_func=lambda f: LABELS[f][0], default="rainfall",
                             label_visibility="collapsed") or "rainfall"
    st.write(READ[f])
    q = ui.ranges()[f].unstack("quantile").sort_values(0.5)
    names = [ui.nice(c) for c in q.index]
    colors = [ui.CROP_COLORS[c] for c in q.index]
    fig = go.Figure()
    fig.add_bar(y=names, x=q[1.0] - q[0.0], base=q[0.0], orientation="h", marker_color=colors, opacity=.4, width=.6, hoverinfo="skip")
    fig.add_bar(y=names, x=q[0.75] - q[0.25], base=q[0.25], orientation="h", marker_color=colors, width=.6,
                customdata=q[[0.0, 0.5, 1.0]].to_numpy(),
                hovertemplate="<b>%{y}</b><br>%{customdata[0]:.1f} to %{customdata[2]:.1f}, middle %{customdata[1]:.1f}<extra></extra>")
    name, unit = LABELS[f]
    fig.update_xaxes(title=name + (f" ({unit})" if unit else ""), side="top")
    fig.update_yaxes(showgrid=False)
    ui.chart(fig, 680, barmode="overlay", showlegend=False)
    st.caption("Faint: lowest to highest value. Solid: the middle half. From the 1,760 training rows only. "
               "The dataset gives N, P and K without a unit; kg/ha is the usual reading.")
