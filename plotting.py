import numpy as np
import plotly.graph_objects as go
from sympy import lambdify

# Explicit exports
__all__ = ["plot_signal", "plot_fft"]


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

def plot_fft(expr, t):
    # Convert SymPy expression to a NumPy-callable function
    f = lambdify(t, expr, modules=["numpy"])

    # Sample the signal
    time = np.linspace(0, 10, 1024)

    try:
        signal = f(time)
    except Exception:
        return None, None

    # FFT
    fft_values = np.fft.fft(signal)

    frequencies = np.fft.fftfreq(len(time), d=(time[1] - time[0]))

    magnitude = np.abs(fft_values)
    phase = np.angle(fft_values)

    # Magnitude Plot
    mag_fig = go.Figure()

    mag_fig.add_trace(
        go.Scatter(
            x=frequencies,
            y=magnitude,
            mode="lines",
            name="Magnitude"
        )
    )

    mag_fig.update_layout(
        title="Magnitude Spectrum",
        xaxis_title="Frequency",
        yaxis_title="Magnitude"
    )

    # Phase Plot
    phase_fig = go.Figure()

    phase_fig.add_trace(
        go.Scatter(
            x=frequencies,
            y=phase,
            mode="lines",
            name="Phase"
        )
    )

    phase_fig.update_layout(
        title="Phase Spectrum",
        xaxis_title="Frequency",
        yaxis_title="Phase (radians)"
    )

    return mag_fig, phase_fig