"""The method, short enough to explain at a whiteboard."""
import inspect

import streamlit as st

from app import ui
from src.model import CropNet


def render():
    s = ui.summary()
    p = s["params"]
    st.title("How it works", anchor=False)

    st.subheader("Why a network", anchor=False)
    st.write("With all seven readings known, simple models already score above 99% on this data. The hard part is a field with readings "
             "missing. A network can be trained on incomplete examples, so it learns to use the readings it gets.")

    st.subheader("The network", anchor=False)
    st.graphviz_chart(f'''digraph {{ rankdir=LR; bgcolor="transparent"; ranksep=.35;
        node [shape=box, style="filled", color="{ui.RULE}", fillcolor="{ui.PANEL}", fontcolor="{ui.INK}", fontname="Helvetica", fontsize=13, margin=".18,.12"];
        edge [color="{ui.SOFT}"];
        a [label="7 readings\\n(unknown = NaN)"]; b [label="{p['n_bins']} bins + 1 known flag\\nper reading"];
        c [label="{p['n_layers']} hidden layer{'s' if p['n_layers'] > 1 else ''}\\n{p['width']} neurons each"]; d [label="22 scores"];
        e [label="softmax\\nprobabilities", fillcolor="#24505F"];
        a -> b -> c -> d -> e }}''', width="stretch")
    st.markdown(
        "1. **Bins.** Each reading is placed on its own number line, cut into bins at the training quantiles. Bins below the value "
        "are 1, bins above are 0. Crops occupy narrow bands with sharp edges, and bins make those edges easy to learn.\n"
        "2. **Known flag.** For an unknown reading the bins and the flag are all 0, so \"0 mm of rain\" and \"rain not measured\" look different.\n"
        f"3. **Hiding.** During training about {p['hide_rate']:.0%} of the values are hidden at random, different ones every epoch.\n"
        f"4. **Calibration.** The final scores are divided by one number ({s['temperature']:.2f}), chosen on held-out folds, so that "
        "the confidence matches how often the model is right.")
    with st.expander("The forward pass in PyTorch"):
        st.code(inspect.getsource(CropNet.forward), language="python")

    st.subheader("Training and testing", anchor=False)
    st.markdown(
        f"1. **Split once.** {s['n_train']:,} fields to learn from, {s['n_test']} set aside for the test.\n"
        f"2. **Search on the training fields only.** Optuna tried {s['n_trials']} settings with 5-fold cross-validation, aiming for "
        "macro F1 averaged over 0, 1, 2 and 3 hidden readings.\n"
        "3. **Bin edges come from training rows only,** separately in each fold, so validation rows never influence them.\n"
        f"4. **Retrain the winner** on all training fields for {s['epochs']} epochs with AdamW and a one-cycle learning rate.\n"
        "5. **Score once on the test fields,** then log and register the model in MLflow.")

    st.subheader("What to measure next", anchor=False)
    st.write("For each missing reading, the app tries typical values from every crop that is still possible, weighted by how likely "
             "that crop is, and records the network's confidence. It suggests the reading with the highest average.")
    st.caption("Versions: " + ", ".join(f"{k} {v.split('+')[0]}" for k, v in s["versions"].items()) + f". The network has {s['n_weights']:,} weights.")
