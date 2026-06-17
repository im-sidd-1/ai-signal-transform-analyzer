import numpy as np
import plotly.graph_objects as go
from sympy import lambdify
import sympy as sp

# Explicit exports
__all__ = ["plot_signal", "plot_fft"]
__all__.append("plot_pole_zero")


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


def plot_pole_zero(laplace_expr, var):
    """
    Create a Pole-Zero Plot (Plotly Figure) for a Laplace-domain expression.

    Parameters:
    - laplace_expr: SymPy expression in variable `var` (usually `s`)
    - var: SymPy symbol representing the complex frequency variable

    Returns:
    - fig: Plotly Figure with poles (x) and zeros (o) on the complex plane,
      or None if plotting cannot be performed.
    """
    try:
        expr_s = sp.simplify(laplace_expr)
        num, den = sp.fraction(expr_s)

        zeros = sp.solve(num, var)
        poles = sp.solve(den, var)

        # Convert SymPy results to numeric complex values when possible
        def to_complex_list(syms):
            out = []
            for s in syms:
                try:
                    c = complex(sp.N(s))
                    out.append(c)
                except Exception:
                    try:
                        # Try splitting into real/imag parts
                        r = float(sp.re(s))
                        im = float(sp.im(s))
                        out.append(complex(r, im))
                    except Exception:
                        # skip unconvertible entries
                        continue
            return out

        zeros_c = to_complex_list(zeros)
        poles_c = to_complex_list(poles)

        # Determine plot ranges
        all_re = [c.real for c in zeros_c] + [c.real for c in poles_c]
        all_im = [c.imag for c in zeros_c] + [c.imag for c in poles_c]

        if all_re and all_im:
            re_min, re_max = min(all_re), max(all_re)
            im_min, im_max = min(all_im), max(all_im)
            padding_re = max(0.5, (re_max - re_min) * 0.2)
            padding_im = max(0.5, (im_max - im_min) * 0.2)
            x_range = [re_min - padding_re, re_max + padding_re]
            y_range = [im_min - padding_im, im_max + padding_im]
        else:
            # default view
            x_range = [-5, 5]
            y_range = [-5, 5]

        fig = go.Figure()

        # Plot zeros (circle markers)
        if zeros_c:
            fig.add_trace(
                go.Scatter(
                    x=[z.real for z in zeros_c],
                    y=[z.imag for z in zeros_c],
                    mode="markers",
                    marker=dict(symbol="circle-open", size=12, color="blue"),
                    name="Zeros",
                )
            )

        # Plot poles (x markers)
        if poles_c:
            fig.add_trace(
                go.Scatter(
                    x=[p.real for p in poles_c],
                    y=[p.imag for p in poles_c],
                    mode="markers",
                    marker=dict(symbol="x", size=12, color="red"),
                    name="Poles",
                )
            )

        # Add axis lines
        fig.add_shape(type="line", x0=x_range[0], x1=x_range[1], y0=0, y1=0, line=dict(color="black", width=1))
        fig.add_shape(type="line", x0=0, x1=0, y0=y_range[0], y1=y_range[1], line=dict(color="black", width=1))

        fig.update_layout(
            title="Pole-Zero Plot",
            xaxis_title="Real Axis",
            yaxis_title="Imaginary Axis",
            xaxis=dict(range=x_range, zeroline=False),
            yaxis=dict(range=y_range, zeroline=False),
            width=700,
            height=600,
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        )

        return fig
    except Exception:
        return None