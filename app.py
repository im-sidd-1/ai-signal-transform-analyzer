import streamlit as st
from sympy import symbols, latex
from transforms import (
    parse_function,
    get_laplace,
    get_fourier,
    
)
from plotting import plot_signal

# Define symbolic variable
t = symbols('t')

# Page Title
st.title("AI-Assisted Signal Transform Analyzer")

st.write(
    "Enter a mathematical function and visualize its transforms."
)

# User Input
expression = st.text_input(
    "Enter a function f(t):",
    "exp(-2*t)*sin(3*t)"
)

if expression:
    try:
        # Parse the function
        f = parse_function(expression)

        # Display parsed function
        st.subheader("Parsed Function")
        st.latex(latex(f))

        # Plot original signal
        st.subheader("Original Signal")
        fig = plot_signal(f, t)
        st.plotly_chart(fig, use_container_width=True)

        # Transform Buttons
        col1, col2 = st.columns(2)

        # Laplace Transform
        with col1:
            if st.button("Laplace Transform"):
                laplace_result = get_laplace(f, t)

                st.subheader("Laplace Transform")

                st.latex(
                    r"\mathcal{L}\{f(t)\} = " +
                    latex(laplace_result)
                )

        # Fourier Transform
        with col2:
            if st.button("Fourier Transform"):
                fourier_result = get_fourier(f, t)

                st.subheader("Fourier Transform")

                st.latex(
                    r"\mathcal{F}\{f(t)\} = " +
                    latex(fourier_result)
                )
        # Z-Transform
        
    except Exception as e:
        st.error(f"Error: {e}")