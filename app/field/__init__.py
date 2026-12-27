"""Two small custom components: the live field and the crop book. Both share the drawings in plants.js."""
from pathlib import Path

import streamlit as st

_HERE = Path(__file__).parent


def _component(name: str):
    read = lambda file: (_HERE / file).read_text(encoding="utf-8")
    return st.components.v2.component(f"agropredict_{name}", html=read(f"{name}.html"), css=read(f"{name}.css"),
                                      js=read("plants.js") + read(f"{name}.js"))


scene = _component("scene")
book = _component("book")
