"""What Optuna tried and what MLflow recorded."""
import numpy as np
import plotly.graph_objects as go
import streamlit as st

from app import ui

PARAMS = {"lr": "Learning rate", "dropout": "Dropout", "hide_rate": "Share of values hidden in training",
          "weight_decay": "Weight decay", "n_layers": "Hidden layers", "width": "Neurons per layer",
          "n_bins": "Bins per input", "batch_size": "Batch size"}


def show_search(s, t):
    """All trials, with a button that replays the search in the order it happened."""
    nb = next(b["cv_score"] for b in s["baselines_cv"] if b["model"] == ui.SKIP)
    fill = next(b["cv_score"] for b in s["baselines_cv"] if b["model"] == ui.FILL)

    def traces(n):
        seen = t[t.trial < n]
        done, stopped = seen[seen.state == "complete"], seen[seen.state != "complete"]
        return [go.Scatter(x=stopped.trial + 1, y=stopped.score, mode="markers", name="Stopped early (fewer folds)",
                           marker=dict(size=9, color=ui.GREY, symbol="x"), hovertemplate="trial %{x}<br>%{y:.4f}<extra></extra>"),
                go.Scatter(x=done.trial + 1, y=done.score, mode="markers", name="Completed", marker=dict(size=11, color=ui.ACCENT),
                           hovertemplate="trial %{x}<br>%{y:.4f}<extra></extra>"),
                go.Scatter(x=done.trial + 1, y=done.score.cummax(), mode="lines", name="Best so far",
                           line=dict(color=ui.INK, width=2, shape="hv"), hoverinfo="skip")]
    fig = go.Figure(traces(len(t)), frames=[go.Frame(data=traces(n), name=str(n)) for n in range(1, len(t) + 1)])
    fig.add_scatter(x=[1, len(t)], y=[nb, nb], mode="lines", name="Naive Bayes, gaps skipped",
                    line=dict(color=ui.SKY, width=2, dash="dash"), hoverinfo="skip")
    pad = (t.score.max() - t.score.min()) * .08
    fig.update_xaxes(title="trial", range=[0, len(t) + 1])
    fig.update_yaxes(title="cross-validation score", tickformat=".3f", range=[t.score.min() - pad, max(t.score.max(), nb) + pad])
    play = dict(frame=dict(duration=130, redraw=False), transition=dict(duration=0), fromcurrent=False)
    ui.chart(fig, 440, margin=dict(l=8, r=8, t=70, b=8), updatemenus=[dict(
        type="buttons", x=1, xanchor="right", y=1.2, yanchor="top", bgcolor=ui.ACCENT, bordercolor=ui.ACCENT, font=dict(color=ui.PAGE),
        buttons=[dict(label="Replay the search", method="animate", args=[None, play])])])
    st.caption("Score: macro F1 averaged over fields with 0, 1, 2 and 3 values hidden. Naive Bayes with gaps filled by the median "
               f"scores {fill:.3f}, which is off the bottom of this chart.")


def render():
    s, t = ui.summary(), ui.table("trials.csv")
    done, stopped = t[t.state == "complete"], t[t.state != "complete"]
    best = t[t.trial == s["best_trial"]].iloc[0]

    st.title(f"{len(t)} tuning trials", anchor=False)
    st.write(f"Optuna proposed {len(t)} networks. {len(done)} ran on all five cross-validation folds"
             + (f" and {len(stopped)} were stopped early because they kept losing to the best one. " if len(stopped) else ". ")
             + "MLflow recorded the settings, scores and loss "
             "curve of each one. This page reads an export of those runs.")

    st.subheader("Score per trial", anchor=False)
    show_search(s, t)

    st.subheader("Effect of each setting", anchor=False)
    left, right = st.columns([1, 1.4], gap="large")
    imp = s["param_importance"]
    with left:
        if not imp:
            st.write("Too few completed trials to rank the settings. Train with more trials to see this.")
        k = list(imp)[::-1]
        fig = go.Figure(go.Bar(y=[PARAMS[i] for i in k], x=[imp[i] for i in k], orientation="h", marker_color=ui.LEAF,
                               hovertemplate="%{y}: %{x:.0%}<extra></extra>"))
        fig.update_xaxes(title="share of variation", tickformat=".0%"); fig.update_yaxes(showgrid=False)
        if imp:
            ui.chart(fig, 360)
    with right:
        p = st.selectbox("Setting", list(imp) or list(PARAMS), format_func=PARAMS.get, width=320)
        x = done[p].astype(str) if p in ("width", "n_bins", "batch_size", "n_layers") else done[p]
        fig = go.Figure(go.Scatter(x=x, y=done.score, mode="markers", customdata=done.trial + 1,
                                   marker=dict(size=10, color=[ui.ACCENT if i == s["best_trial"] else ui.DIM for i in done.trial]),
                                   hovertemplate="trial %{customdata}<br>%{y:.4f}<extra></extra>"))
        fig.update_xaxes(title=PARAMS[p], type="log" if p in ("lr", "weight_decay") else None)
        if p in ("width", "n_bins", "batch_size", "n_layers"):
            fig.update_xaxes(type="category", categoryorder="array", categoryarray=[str(v) for v in sorted(done[p].unique())])
        fig.update_yaxes(title="score", tickformat=".3f")
        ui.chart(fig, 290, showlegend=False)
        st.caption("Yellow dot: the winning trial.")

    st.subheader("Loss curves", anchor=False)
    options = done.sort_values("score", ascending=False).trial.tolist()
    pick = st.selectbox("Trial", options, format_func=lambda i: f"Trial {i + 1}, score {done.set_index('trial').score[i]:.4f}", width=320)
    c = ui.table("loss_curves.csv").query("trial == @pick")
    fig = go.Figure()
    for col, name, color in (("train_loss", "Training loss (values hidden)", ui.ACCENT), ("val_loss", "Validation loss (all values known)", ui.LEAF)):
        fig.add_scatter(x=c.epoch, y=c[col], mode="lines", name=name, line=dict(color=color, width=3), hovertemplate="%{y:.3f}")
    fig.update_xaxes(title="epoch"); fig.update_yaxes(title="cross-entropy loss", type="log", dtick=1)
    ui.chart(fig, 340, hovermode="x unified")
    st.caption("Training loss stays higher because training is the harder task: random values are hidden, and dropout is on. "
               "Overfitting would show as validation loss turning upwards.")

    st.subheader("All trials", anchor=False)
    show = t.sort_values(["state", "score"], ascending=[True, False])
    show = show.assign(trial=show.trial + 1)[["trial", "state", "score", *PARAMS, "seconds"]]
    st.dataframe(show.rename(columns={**PARAMS, "trial": "Trial", "state": "State", "score": "Score", "seconds": "Seconds"}),
                 hide_index=True, width="stretch",
                 column_config={"Score": st.column_config.NumberColumn(format="%.4f"),
                                "Learning rate": st.column_config.NumberColumn(format="%.5f"),
                                "Weight decay": st.column_config.NumberColumn(format="%.1e"),
                                "Dropout": st.column_config.NumberColumn(format="%.2f"),
                                PARAMS["hide_rate"]: st.column_config.NumberColumn(format="%.2f")})
    st.write("To see the original runs, go to the project folder, run "
             "`mlflow ui --backend-store-uri sqlite:///mlflow.db`, then open http://127.0.0.1:5000.")
