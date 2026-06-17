import streamlit as st
from sympy import symbols, latex
from transforms import parse_function, get_laplace, get_fourier
from plotting import (
    plot_signal,
    # plot_fft
)
from pdf_export import generate_pdf
import datetime

# Define symbolic variable
t = symbols("t")
# Laplace domain symbol
s = symbols("s")

# Configure the page layout for a polished engineering dashboard
st.set_page_config(
    page_title="AI-Assisted Signal Transform Analyzer",
    layout="wide",
    page_icon="📈",
)


def inject_custom_css():
    """Inject lightweight CSS for card styling, spacing, and typography."""
    st.markdown(
        """
        <style>
        body, .main, .block-container, .css-1d391kg, .css-1y4p8pa {background: #000000 !important; color: #ffffff !important;}
        .dashboard-header {margin-bottom: 1rem; padding: 1.5rem 1.5rem 1.8rem; border-radius: 20px; background: #111111; color: #ffffff;}
        .dashboard-title {font-size:2.8rem; font-weight:800; color:#ffffff; margin-bottom:0.2rem;}
        .dashboard-subtitle {font-size:1rem; color:#d1d5db; line-height:1.6; margin-top:0; margin-bottom:1.5rem;}
        .card {background:#111111; border:1px solid rgba(255,255,255,0.08); border-radius:18px; padding:24px; box-shadow:0 16px 40px rgba(0,0,0,0.5); margin-bottom:24px;}
        .card-secondary {background:#0f172a; border:1px solid rgba(255,255,255,0.10);}
        .card-title {font-size:1.05rem; font-weight:700; margin-bottom:0.75rem; color:#ffffff;}
        .card-caption {font-size:0.95rem; color:#d1d5db; margin-bottom:1rem;}
        .input-examples {font-size:0.95rem; color:#d1d5db; line-height:1.7; margin-top:-0.25rem;}
        .input-examples code {background:rgba(255,255,255,0.08); color:#ffffff; padding:2px 6px; border-radius:6px;}
        .stButton>button {border-radius:12px; padding:10px 18px; background:#2563eb; color:#ffffff; border:none;}
        .stButton>button:hover {background:#1d4ed8;}
        .stTextInput>div>div>input {border-radius:12px; background:#111111; color:#ffffff; border:1px solid rgba(255,255,255,0.12);}
        .stTextInput>div>div>input:focus {border-color:#2563eb;}
        .stTabs [role="tab"] {border-radius:10px 10px 0 0; background:#111111; color:#d1d5db;}
        .stTabs [role="tab"][data-selected="true"] {background:#2563eb; color:#ffffff;}
        .stExpanderHeader {border-radius:12px; color:#ffffff;}
        .streamlit-expanderHeader {color:#ffffff;}
        .stMarkdown, .css-1lcbmhc, .css-1bn78lx {color:#ffffff;}
        .stTextInput>label, .stCheckbox>label, .stRadio>label {color:#ffffff;}
        .stSidebar .css-1d391kg {background: #050505; color:#ffffff;}
        .stSidebar .sidebar-content {background: #050505; color:#ffffff;}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar():
    """Render the dashboard sidebar with project navigation and notes."""
    st.sidebar.title("AI-Assisted Signal Transform Analyzer")
    st.sidebar.markdown(
        """
        Use the sidebar to navigate between analysis stages.
        - Signal Analysis
        - Laplace Transform
        - Fourier Transform
        - About
        """
    )
    st.sidebar.markdown("---")
    st.sidebar.markdown("#### Quick tips")
    st.sidebar.markdown(
        """
        - Use `t` as the time variable.
        - Enter SymPy-compatible syntax.
        - Examples appear below the input.
        """
    )
    st.sidebar.markdown("---")
    st.sidebar.markdown(
        "A polished dashboard intended for engineering demos, portfolios, and interviews."
    )


def get_expression_input(default="exp(-2*t)*sin(3*t)"):
    """Render the function input field and provide example expressions."""
    expression = st.text_input(
        "Enter Signal f(t)",
        value=default,
        placeholder="e^(-2t)sin(3t), sin(5t), (t+1)^2, 1/(t+1)",
    )

    # Immediate validation and helpful examples/help
    st.markdown(
        """
        <div class="input-examples">
        Examples: <code>e^(-2t)sin(3t)</code>, <code>sin(5t)</code>, <code>(t+1)^2</code>, <code>1/(t+1)</code>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.expander("Input Help & Supported Syntax"):
        st.markdown(
            """
            - Implicit multiplication supported: `5t` -> `5*t`
            - Use `^` or `**` for powers: `t^2` or `t**2`
            - Common functions: `sin`, `cos`, `exp`, `log`, `sqrt`
            - Use `e^x` for exponentials: `e^( -2t )` or `exp(-2*t)`
            - Fractions and parentheses supported: `1/(t+1)`
            """
        )

    # Basic validation: try parsing and show helpful error messages
    try:
        # Use the project's parse_function to validate without raising raw exceptions
        from transforms import parse_function

        _ = parse_function(expression)
        st.success("Expression parsed successfully.")
    except Exception as e:
        st.error(f"Invalid expression: {e}")

    return expression.strip()


def reset_transform_state(expression):
    """Reset cached transform results if the user changes the input expression."""
    if "last_expression" not in st.session_state:
        st.session_state.last_expression = ""
        st.session_state.laplace_result = None
        st.session_state.fourier_result = None

    if st.session_state.last_expression != expression:
        st.session_state.last_expression = expression
        st.session_state.laplace_result = None
        st.session_state.fourier_result = None


def render_transform_card(title, content=None, placeholder="Press the compute button to render the equation"):
    """Render a styled card containing a transform equation or placeholder text."""
    st.markdown(
        f'<div class="card"><div class="card-title">{title}</div></div>',
        unsafe_allow_html=True,
    )
    if content is not None:
        st.markdown('<div class="card"><div class="latex-card">', unsafe_allow_html=True)
        st.latex(content)
        st.markdown('</div></div>', unsafe_allow_html=True)
    else:
        st.markdown(
            f'<div class="card-secondary"><div class="card-caption">{placeholder}</div></div>',
            unsafe_allow_html=True,
        )


def render_signal_analysis(expression):
    """Render the signal analysis tab including parsing and original signal plot."""
    st.markdown(
        '<div class="card"><div class="card-title">Signal Analysis</div>'
        '<div class="card-caption">Parse the input expression and visualize the time-domain waveform.</div></div>',
        unsafe_allow_html=True,
    )

    if not expression:
        st.info("Enter a signal expression to see the analysis.")
        return None

    try:
        f = parse_function(expression)
    except Exception as error:
        st.error(f"Unable to parse expression: {error}")
        return None

    col1, col2 = st.columns([2, 3], gap="large")

    with col1:
        st.markdown(
            '<div class="card-secondary"><div class="card-title">Parsed Function</div>'
            '<div class="card-caption">SymPy representation of your submitted signal.</div></div>',
            unsafe_allow_html=True,
        )
        st.latex(latex(f))

    with col2:
        st.markdown(
            '<div class="card"><div class="card-title">Original Signal</div></div>',
            unsafe_allow_html=True,
        )
        fig = plot_signal(f, t)
        st.plotly_chart(fig, use_container_width=True)

    return f


def render_laplace_tab(expression):
    """Render the Laplace transform tab and compute the symbolic result."""
    st.markdown(
        '<div class="card"><div class="card-title">Laplace Transform</div>'
        '<div class="card-caption">Convert the time-domain signal into the complex frequency domain.</div></div>',
        unsafe_allow_html=True,
    )

    if not expression:
        st.info("Please enter a signal expression in the Signal Analysis tab.")
        render_transform_card("Laplace Transform Result")
        return

    try:
        f = parse_function(expression)
    except Exception as error:
        st.error(f"Unable to parse expression: {error}")
        render_transform_card("Laplace Transform Result")
        return

    col1, col2 = st.columns([2, 3], gap="large")

    with col1:
        st.markdown(
            '<div class="card-secondary"><div class="card-title">Compute</div>'
            '<div class="card-caption">Run the symbolic Laplace transform for the current signal.</div></div>',
            unsafe_allow_html=True,
        )
        if st.button("Compute Laplace Transform", key="laplace_button"):
            try:
                st.session_state.laplace_result = get_laplace(f, t)
            except Exception as error:
                st.error(f"Laplace transform failed: {error}")

        # Pole-Zero Analysis button (lazy compute and plotting)
        if st.button("Pole-Zero Analysis", key="pz_button"):
            try:
                laplace_expr = st.session_state.get("laplace_result")
                if laplace_expr is None:
                    laplace_expr = get_laplace(f, t)
                    st.session_state.laplace_result = laplace_expr

                # Display Laplace expression
                st.subheader("Laplace Transform")
                st.latex(r"\mathcal{L}\{f(t)\} = " + latex(laplace_expr))

                # Compute poles and zeros (lazy import to avoid import-time errors)
                try:
                    from transforms import compute_poles_zeros
                except Exception:
                    compute_poles_zeros = None

                if compute_poles_zeros is not None:
                    poles, zeros = compute_poles_zeros(laplace_expr)
                else:
                    poles, zeros = [], []

                # Display zeros
                st.subheader("Zeros")
                if zeros:
                    for z in zeros:
                        st.latex(latex(z))
                else:
                    st.info("No zeros found for this Laplace expression.")

                # Display poles
                st.subheader("Poles")
                if poles:
                    for p in poles:
                        st.latex(latex(p))
                else:
                    st.info("No poles found for this Laplace expression.")

                # Generate and show pole-zero plot
                from plotting import plot_pole_zero

                pz_fig = plot_pole_zero(laplace_expr, s)
                if pz_fig is not None:
                    st.subheader("Pole-Zero Plot")
                    st.plotly_chart(pz_fig, use_container_width=True)
                else:
                    st.warning("Unable to generate Pole-Zero plot for this expression.")

            except Exception as error:
                st.warning(f"Pole-Zero analysis failed: {error}")

        with st.expander("What is the Laplace Transform?"):
            st.write(
                "The Laplace transform converts a time-domain signal into a complex-valued representation. "
                "It is widely used in control systems, circuit analysis, and differential equations."
            )

    with col2:
        if st.session_state.get("laplace_result") is not None:
            result_expr = st.session_state.laplace_result
            render_transform_card(
                "Laplace Transform Result",
                r"\mathcal{L}\{f(t)\} = " + latex(result_expr),
            )
        else:
            render_transform_card("Laplace Transform Result")

        # Export PDF report button
        if st.button("Export Analysis Report"):
            try:
                # Gather data for report
                project_name = "AI-Assisted Signal Transform Analyzer"
                now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                input_expr = expression

                laplace_expr = st.session_state.get("laplace_result")
                # compute fourier_result if present
                fourier_expr = st.session_state.get("fourier_result")

                # Ensure figures are available or compute them
                signal_fig = None
                mag_fig = None
                phase_fig = None
                pz_fig = None

                try:
                    signal_fig = plot_signal(parse_function(input_expr), t)
                except Exception:
                    signal_fig = None

                try:
                    from plotting import plot_fft, plot_pole_zero

                    mag_fig, phase_fig = plot_fft(parse_function(input_expr), t)
                except Exception:
                    mag_fig = None
                    phase_fig = None

                try:
                    if laplace_expr is None:
                        laplace_expr = get_laplace(parse_function(input_expr), t)
                        st.session_state.laplace_result = laplace_expr
                    pz_fig = plot_pole_zero(laplace_expr, s)
                except Exception:
                    pz_fig = None

                # Poles and zeros
                poles = []
                zeros = []
                try:
                    from transforms import compute_poles_zeros
                    poles, zeros = compute_poles_zeros(laplace_expr) if laplace_expr is not None else ([], [])
                except Exception:
                    poles, zeros = [], []

                report_data = {
                    "project_name": project_name,
                    "datetime": now,
                    "input_expr": input_expr,
                    "laplace_expr": laplace_expr,
                    "fourier_expr": fourier_expr,
                    "poles": poles,
                    "zeros": zeros,
                    "figs": {
                        "signal": signal_fig,
                        "mag": mag_fig,
                        "phase": phase_fig,
                        "pz": pz_fig,
                    },
                }

                pdf_bytes = generate_pdf(report_data)
                if pdf_bytes:
                    st.success("PDF report generated")
                    st.download_button("Download Report", data=pdf_bytes, file_name="analysis_report.pdf", mime="application/pdf")
                else:
                    st.error("Failed to generate PDF report.")

            except Exception as e:
                st.error(f"Export failed: {e}")


def render_fourier_tab(expression):
    """Render the Fourier transform tab and compute the symbolic result."""
    st.markdown(
        '<div class="card"><div class="card-title">Fourier Transform</div>'
        '<div class="card-caption">Analyze the frequency components of the signal.</div></div>',
        unsafe_allow_html=True,
    )

    if not expression:
        st.info("Please enter a signal expression in the Signal Analysis tab.")
        render_transform_card("Fourier Transform Result")
        return

    try:
        f = parse_function(expression)
    except Exception as error:
        st.error(f"Unable to parse expression: {error}")
        render_transform_card("Fourier Transform Result")
        return

    col1, col2 = st.columns([2, 3], gap="large")

    with col1:
        st.markdown(
            '<div class="card-secondary"><div class="card-title">Compute</div>'
            '<div class="card-caption">Run the symbolic Fourier transform for the current signal.</div></div>',
            unsafe_allow_html=True,
        )
        if st.button("Compute Fourier Transform", key="fourier_button"):
            try:
                # Compute symbolic Fourier result
                st.session_state.fourier_result = get_fourier(f, t)

                # Lazy import plotting and compute FFT plots
                from plotting import plot_fft

                mag_fig, phase_fig = plot_fft(f, t)
                st.session_state.mag_fig = mag_fig
                st.session_state.phase_fig = phase_fig

            except Exception as error:
                st.error(f"Fourier transform failed: {error}")

        with st.expander("What is the Fourier Transform?"):
            st.write(
                "The Fourier transform decomposes a signal into its sinusoidal frequency components. "
                "It is essential for spectral analysis, filtering, and signal processing design."
            )

    with col2:
        if st.session_state.get("fourier_result") is not None:
            result_expr = st.session_state.fourier_result
            render_transform_card(
                "Fourier Transform Result",
                r"\mathcal{F}\{f(t)\} = " + latex(result_expr),
            )
        else:
            render_transform_card("Fourier Transform Result")
        # Display FFT plots if available
        if st.session_state.get("mag_fig") is not None:
            st.subheader("Magnitude Spectrum")
            st.plotly_chart(st.session_state.mag_fig, use_container_width=True)

            st.subheader("Phase Spectrum")
            st.plotly_chart(st.session_state.phase_fig, use_container_width=True)
        else:
            st.markdown(
                '<div class="card-secondary"><div class="card-title">Frequency Spectrum (Future)</div>'
                '<div class="card-caption">Frequency spectrum rendering is prepared for future compatibility and dashboard expansion.</div></div>',
                unsafe_allow_html=True,
            )


def render_about_tab():
    """Render the About tab with project details and feature summary."""
    st.markdown(
        '<div class="card"><div class="card-title">About</div>'
        '<div class="card-caption">This dashboard is built to demonstrate polished signal analysis and symbolic transform computation.</div></div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div class="card">
        ### Why this tool?
        - Professional engineering dashboard layout.
        - SymPy-based symbolic parsing and transforms.
        - Plotly waveform visualization.
        - Tabbed UI for clear workflow separation.
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div class="card-secondary">
        <div class="card-title">Features</div>
        - Signal Analysis tab with waveform rendering.
        - Dedicated Laplace and Fourier transform tabs.
        - Expandable explanations for transform theory.
        - Responsive layout for desktop screens.
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div class="card">
        <div class="card-title">How to use</div>
        1. Enter a time-domain expression in Signal Analysis.
        2. Review the parsed function and waveform.
        3. Compute Laplace or Fourier transforms in their tabs.
        4. Use the examples to explore different signals.
        </div>
        """,
        unsafe_allow_html=True,
    )


def main():
    inject_custom_css()
    render_sidebar()

    st.markdown(
        '<div class="dashboard-header">'
        '<div class="dashboard-title">AI-Assisted Signal Transform Analyzer</div>'
        '<div class="dashboard-subtitle">Professional signal processing dashboard for symbolic time-domain analysis, Laplace and Fourier transforms.</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    expression = get_expression_input()
    reset_transform_state(expression)

    tabs = st.tabs(["Signal Analysis", "Laplace Transform", "Fourier Transform", "About"])
    with tabs[0]:
        render_signal_analysis(expression)
    with tabs[1]:
        render_laplace_tab(expression)
    with tabs[2]:
        render_fourier_tab(expression)
    with tabs[3]:
        render_about_tab()


if __name__ == "__main__":
    main()
