import numpy as np
import plotly.graph_objects as go
from sympy import lambdify


def plot_signal(expr, t):
    f = lambdify(t, expr, modules=["numpy"])

    x = np.linspace(0, 10, 1000)
    y = f(x)

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=x,
            y=y,
            mode="lines",
            name="f(t)"
        )
    )

    fig.update_layout(
        title="Original Signal",
        xaxis_title="Time (t)",
        yaxis_title="Amplitude"
    )

    return fig