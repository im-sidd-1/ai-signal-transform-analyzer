from sympy import symbols, sympify
from sympy.integrals.transforms import (
    laplace_transform,
    fourier_transform,
    
)

t = symbols('t')
s = symbols('s')
w = symbols('w')


def parse_function(expr):
    return sympify(expr)


def get_laplace(expr, t):
    return laplace_transform(expr, t, s, noconds=True)


def get_fourier(expr, t):
    return fourier_transform(expr, t, w)

