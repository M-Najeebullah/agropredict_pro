"""Start with:  streamlit run app/streamlit_app.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st  # noqa: E402

from src.config import MODEL_PATH, RESULTS_DIR  # noqa: E402

LOGO = str(ROOT / "app" / "static" / "logo.svg")
st.set_page_config(page_title="AgroPredict", page_icon=LOGO, layout="wide")

if not MODEL_PATH.exists() or not (RESULTS_DIR / "summary.json").exists():
    st.error("There is no trained model yet. Run `python -m src.train` in the project folder, then reload.")
    st.stop()

from app import ui  # noqa: E402
from app.views import crops, experiments, find, how, results  # noqa: E402

ui.css()
st.logo(LOGO, size="large")
home = st.Page(find.render, title="Find a crop", url_path="find", default=True)
st.session_state["home"] = home              # so the crop book can jump back here
page = st.navigation([
    home,
    st.Page(crops.render, title="Crops", url_path="crops"),
    st.Page(experiments.render, title="Experiments", url_path="experiments"),
    st.Page(results.render, title="Results", url_path="results"),
    st.Page(how.render, title="How it works", url_path="how"),
], position="top")
page.run()
ui.footer()
