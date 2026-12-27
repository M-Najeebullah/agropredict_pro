"""How good the final model is, compared with two baselines, and where it fails."""
import numpy as np
import plotly.graph_objects as go
import streamlit as st

from app import ui


def render():
    s, m = ui.summary(), ui.table("missing_values.csv")
    f1 = m.pivot(index="missing", columns="model", values="f1_macro")

    st.title(f"Results on {s['n_test']} test fields", anchor=False)
    st.write("No model saw these fields during training. Choose how many of the seven readings are hidden.")
    k = st.segmented_control("Readings hidden", list(f1.index), default=3, format_func=lambda n: f"{n} hidden") 
    k = 3 if k is None else k
    acc = m.pivot(index="missing", columns="model", values="accuracy").loc[k]
    st.html('<div class="duel">' + "".join(
        f'<div style="--c:{ui.MODEL_COLORS[name]}"><h3>{ui.MODEL_SHORT[name]}</h3><b>{acc[name]:.0%}</b><div class="squares" role="img" '
        f'aria-label="{round(acc[name] * 100)} of 100 fields correct">'
        + "".join(f'<i class="{"ok" if i < round(acc[name] * 100) else ""}"></i>' for i in range(100)) + "</div></div>"
        for name in (ui.NET, ui.FILL, ui.SKIP)) + "</div>")
    st.caption("Each square is one field in 100. Coloured: the right crop was named.")

    fig = go.Figure()
    fig.add_vline(x=k, line=dict(color=ui.DIM, width=2, dash="dot"))
    for name in (ui.FILL, ui.SKIP, ui.NET):
        fig.add_scatter(x=f1.index, y=f1[name], mode="lines+markers", name=ui.MODEL_SHORT[name],
                        line=dict(color=ui.MODEL_COLORS[name], width=4 if name == ui.NET else 2.5, dash="dash" if name == ui.SKIP else "solid"),
                        marker=dict(size=9), hovertemplate="%{y:.1%}")
    fig.update_xaxes(title="readings hidden, out of 7", dtick=1)
    fig.update_yaxes(title="macro F1", tickformat=".0%", range=[0, 1.03])
    ui.chart(fig, 380, hovermode="x unified")
    gap = f1[ui.NET] - f1[ui.SKIP]
    st.write("Filling a gap with the median, the usual approach, treats a guess as a real reading. CropNet was trained with readings "
             "hidden, so it works from the ones that are left.")
    st.write(f"Naive Bayes with the missing readings left out of its formula ties with CropNet: they are never more than "
             f"{gap.abs().max() * 100:.1f} points apart. It assumes the readings are independent within each crop, which holds in "
             "this dataset. Whether CropNet would do better on real farm data is untested.")

    st.subheader("All seven readings known", anchor=False)
    st.write(f"{s['test_wrong']} of {s['n_test']} were wrong ({s['test_accuracy']:.1%} accuracy). With complete readings the "
             f"network is no better than Naive Bayes, which got {round((1 - m[(m.model == ui.FILL) & (m.missing == 0)].accuracy.iloc[0]) * s['n_test'])} wrong.")
    w = ui.table("mistakes.csv")
    if len(w):
        st.dataframe(w.assign(confidence=(w.confidence * 100).round(), really=w.crop.map(ui.nice), said=w.predicted.map(ui.nice))
                     [["really", "said", "confidence", "rainfall"]]
                     .rename(columns={"really": "Actual crop", "said": "Predicted", "confidence": "Confidence", "rainfall": "Rain (mm)"}),
                     hide_index=True, width=620,
                     column_config={"Confidence": st.column_config.NumberColumn(format="%d%%"),
                                    "Rain (mm)": st.column_config.NumberColumn(format="%.0f")})
        low = int((w.confidence < .9).sum())
        st.write(f"The app would have shown {'all' if low == len(w) else low} of these as undecided, "
                 "because confidence was under 90%.")
    with st.expander("Confusion matrix"):
        cm = ui.table("confusion_matrix.csv", index_col=0)
        names, z = [ui.nice(c) for c in cm.index], cm.to_numpy()
        diagonal = np.eye(len(z), dtype=bool)
        fig = go.Figure()
        for grid, color in ((np.where(~diagonal & (z == 0), 0, np.nan), ui.PANEL), (np.where(diagonal, z, np.nan), ui.LEAF),
                            (np.where(~diagonal & (z > 0), z, np.nan), ui.RED)):
            fig.add_heatmap(z=grid, x=names, y=names, colorscale=[[0, color], [1, color]], showscale=False, xgap=1, ygap=1,
                            hovertemplate="actual %{y}<br>predicted %{x}<br>%{z} fields<extra></extra>")
        fig.update_xaxes(title="predicted", title_standoff=70, tickangle=-90, showgrid=False, dtick=1, tickfont_size=11)
        fig.update_yaxes(title="actual", autorange="reversed", showgrid=False, dtick=1, tickfont_size=11)
        ui.chart(fig, 560)
        st.caption("Green: correct, out of 20 per crop. Red: one or more fields given the wrong crop.")

    st.subheader("Is the confidence accurate?", anchor=False)
    c = ui.table("calibration.csv").query("n >= 20")
    m_ = ui.table("calibration.csv").query("bin in (6, 7)")
    mid = np.average(m_.accuracy, weights=m_.n)
    fig = go.Figure()
    fig.add_scatter(x=[.4, 1], y=[.4, 1], mode="lines", name="Confidence equals accuracy", line=dict(color=ui.GREY, dash="dash", width=2), hoverinfo="skip")
    fig.add_scatter(x=c.confidence, y=c.accuracy, mode="lines+markers+text", name="CropNet", text=[f"{n:,}" for n in c.n],
                    textposition="bottom center", line=dict(color=ui.ACCENT, width=3), marker=dict(size=11),
                    hovertemplate="said %{x:.0%}, right %{y:.0%}<extra></extra>")
    fig.update_xaxes(title="confidence", tickformat=".0%", range=[.38, 1.09])
    fig.update_yaxes(title="share correct", tickformat=".0%", range=[.15, 1.05])
    ui.chart(fig, 380)
    st.write(f"On average they differ by {s['calibration_error'] * 100:.1f} points, because most predictions are both confident and "
             f"correct. Between 60 and 80% confidence, {mid:.0%} of {int(m_.n.sum())} predictions were correct, so treat those "
             "percentages as rough.")
    st.caption("Test fields with 0 to 3 readings hidden. The number beside each point is how many predictions it covers.")

    st.subheader("Limits", anchor=False)
    st.markdown(
        "- The data looks generated: within each crop, values are spread evenly between a fixed minimum and maximum. "
        "Expect lower accuracy on real soil tests.\n"
        "- Prices, yield, irrigation, seed cost and season are not considered.\n"
        "- There are 22 crops. Wheat, sugarcane and potatoes are not among them.\n"
        "- A reading outside the recorded range is treated as the nearest edge of it. The app shows a warning.")
