from sympy import symbols, sympify
from sympy.parsing.sympy_parser import (
    parse_expr,
    standard_transformations,
    implicit_multiplication_application,
    convert_xor,
)
from sympy.integrals.transforms import (
    laplace_transform,
    fourier_transform,
    
)

t = symbols('t')
s = symbols('s')
w = symbols('w')


def parse_function(expr):
    """
    Parse a user-provided expression into a SymPy expression.

    Supports implicit multiplication (e.g. `5t` -> `5*t`) and caret (`^`) for
    exponentiation (converted to `**`). Returns a SymPy expression or raises
    ValueError with a friendly message on parse errors.
    """
    # If already a SymPy expression, return as-is
    from sympy import SympifyError

    if expr is None:
        raise ValueError("Empty expression")

    if not isinstance(expr, str):
        try:
            return sympify(expr)
        except SympifyError as e:
            raise ValueError(f"Unable to interpret expression: {e}")

    transformations = standard_transformations + (
        implicit_multiplication_application,
        convert_xor,
    )

    try:
        # Provide the time symbol `t` in the local namespace for parsing
        return parse_expr(expr, transformations=transformations, local_dict={"t": t})
    except Exception as e:
        raise ValueError(f"Unable to parse expression: {e}")


def get_laplace(expr, t):
    return laplace_transform(expr, t, s, noconds=True)


def get_fourier(expr, t):
    return fourier_transform(expr, t, w)


def compute_poles_zeros(laplace_expr, var=s):
    """
    Extract poles and zeros from a Laplace-domain expression.

    Parameters
    - laplace_expr: SymPy expression in variable `s` (Laplace domain)
    - var: the complex variable symbol (default: `s`)

    Returns
    - (poles, zeros): two lists of SymPy expressions (may be empty)

    Notes: This function attempts to separate numerator and denominator using
    SymPy's `fraction` and solves each for roots using `solve`.
    """
    from sympy import simplify, fraction, solve

    try:
        expr_s = simplify(laplace_expr)
        num, den = fraction(expr_s)

        # Solve numerator = 0 for zeros, denominator = 0 for poles
        zeros = solve(num, var)
        poles = solve(den, var)

        # Ensure lists
        zeros = list(zeros) if zeros is not None else []
        poles = list(poles) if poles is not None else []

        return poles, zeros
    except Exception:
        # On failure, return empty lists (caller will handle warnings)
        return [], []

