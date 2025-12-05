"""
Detailed equation verification and debugging
"""

from mmp_calculator import MMPCalculator
import math

calculator = MMPCalculator()
A = calculator.COEFFICIENTS

# Test values
oil_comp = {
    'H2S': 0.0,
    'CO2': 1.5,
    'N2': 0.8,
    'C1': 45.2,
    'C2': 8.3,
    'C3': 6.1,
    'C4': 4.2,
    'C5': 3.1,
    'C6': 2.5,
    'C7+': 28.3
}

x_H2S = 0.0
x_CO2 = 1.5
x_N2 = 0.8
x_C1 = 45.2
x_C2 = 8.3
x_C3 = 6.1
x_C4 = 4.2
x_C5 = 3.1
x_C6 = 2.5
x_C7plus = 28.3
x_C2_6 = x_C2 + x_C3 + x_C4 + x_C5 + x_C6

T = 180.0
mw_c7 = 215.0
mw_oil = 142.0

print("=" * 70)
print("DETAILED EQUATION BREAKDOWN")
print("=" * 70)

# Term by term calculation
print("\nTERM 1: Base + gas components")
term1 = A['A0']
print(f"  A0 = {A['A0']:.2f}")
print(f"  Initial term1 = {term1:.2f}")

if x_H2S > 0:
    val = A['A1'] * (x_H2S ** 0.8)
    term1 += val
    print(f"  + A1*x_H2S^0.8 = {A['A1']:.2f} * {x_H2S}^0.8 = {val:.2f}")

if x_CO2 > 0:
    val = A['A2'] * (x_CO2 ** 1.38)
    term1 += val
    print(f"  + A2*x_CO2^1.38 = {A['A2']:.2f} * {x_CO2}^1.38 = {val:.2f}")

val = A['A3'] * x_N2
term1 += val
print(f"  + A3*x_N2 = {A['A3']:.2f} * {x_N2} = {val:.2f}")

if x_C1 > 0:
    val = A['A4'] * (x_C1 ** 0.7)
    term1 += val
    print(f"  + A4*x_C1^0.7 = {A['A4']:.2f} * {x_C1}^0.7 = {val:.2f}")

if x_C2 > 0:
    val = A['A5'] * (x_C2 ** 0.8)
    term1 += val
    print(f"  + A5*x_C2^0.8 = {A['A5']:.2f} * {x_C2}^0.8 = {val:.2f}")

print(f"  Term1 total = {term1:.2f}\n")

# Term 2
print("TERM 2: Hydrocarbon components")
term2 = 0
if x_C3 > 0:
    val = A['A6'] * (x_C3 ** 0.8)
    term2 += val
    print(f"  A6*x_C3^0.8 = {A['A6']:.2f} * {x_C3}^0.8 = {val:.2f}")

if x_C4 > 0:
    val = A['A7'] * (x_C4 ** 0.8)
    term2 += val
    print(f"  + A7*x_C4^0.8 = {A['A7']:.2f} * {x_C4}^0.8 = {val:.2f}")

val = A['A8'] * x_C5
term2 += val
print(f"  + A8*x_C5 = {A['A8']:.2f} * {x_C5} = {val:.2f}")

val = A['A9'] * x_C6
term2 += val
print(f"  + A9*x_C6 = {A['A9']:.2f} * {x_C6} = {val:.2f}")

if x_C7plus > 0:
    val = A['A10'] * (x_C7plus ** 0.38)
    term2 += val
    print(f"  + A10*x_C7+^0.38 = {A['A10']:.2f} * {x_C7plus}^0.38 = {val:.2f}")

print(f"  Term2 total = {term2:.2f}\n")

# Term 3
print("TERM 3: Ratio term")
numerator = 1 + x_N2 + x_C1
denominator = 1 + x_CO2 + x_H2S + x_C2_6
ratio = numerator / denominator
print(f"  Numerator = 1 + {x_N2} + {x_C1} = {numerator:.2f}")
print(f"  Denominator = 1 + {x_CO2} + {x_H2S} + {x_C2_6} = {denominator:.2f}")
print(f"  Ratio = {ratio:.4f}")
print(f"  Ratio^0.63 = {ratio**0.63:.4f}")
term3 = A['A11'] * (ratio ** 0.63)
print(f"  Term3 = A11 * ratio^0.63 = {A['A11']:.2f} * {ratio**0.63:.4f} = {term3:.2f}\n")

# Term 4
print("TERM 4: C7+ molecular weight terms")
print(f"  MW_C7+ = {mw_c7}")
print(f"  x_C7+ = {x_C7plus}")
bracket_term = 1 + A['A13'] * (mw_c7 ** -2.8) * ((x_C7plus / 100) ** -1.9)
print(f"  Bracket = 1 + A13*MW^(-2.8)*(x/100)^(-1.9)")
print(f"         = 1 + {A['A13']:.2e} * {mw_c7}^(-2.8) * ({x_C7plus}/100)^(-1.9)")
print(f"         = 1 + {A['A13']:.2e} * {mw_c7**-2.8:.2e} * {(x_C7plus/100)**-1.9:.2f}")
print(f"         = {bracket_term:.6f}")
term4 = A['A12'] * (mw_c7 ** 0.9) * bracket_term
print(f"  Term4 = A12 * MW^0.9 * bracket")
print(f"        = {A['A12']:.2f} * {mw_c7}^0.9 * {bracket_term:.6f}")
print(f"        = {A['A12']:.2f} * {mw_c7**0.9:.2f} * {bracket_term:.6f}")
print(f"        = {term4:.2f}\n")

# Term 5
print("TERM 5: Oil MW and temperature terms")
mw_term = A['A14'] * (mw_oil ** -2)
print(f"  A14*MW_oil^(-2) = {A['A14']:.2e} * {mw_oil}^(-2)")
print(f"                  = {A['A14']:.2e} * {mw_oil**-2:.2e}")
print(f"                  = {mw_term:.2f}")

temp_bracket = 1 + A['A16'] * (T ** 0.9)
print(f"  Temperature bracket = 1 + A16*T^0.9")
print(f"                      = 1 + {A['A16']:.2f} * {T}^0.9")
print(f"                      = 1 + {A['A16']:.2f} * {T**0.9:.2f}")
print(f"                      = {temp_bracket:.6f}")

temp_term = A['A15'] * T * temp_bracket
print(f"  A15*T*(1 + A16*T^0.9) = {A['A15']:.2f} * {T} * {temp_bracket:.6f}")
print(f"                        = {temp_term:.2f}")

term5 = mw_term + temp_term
print(f"  Term5 total = {term5:.2f}\n")

# Term 6
print("TERM 6: Exponential temperature term")
exp_arg = 8.243 / (1 + 0.002177 * T) - 10.91
print(f"  Exponent = 8.243/(1 + 0.002177*T) - 10.91")
print(f"           = 8.243/(1 + 0.002177*{T}) - 10.91")
print(f"           = 8.243/{1 + 0.002177*T} - 10.91")
print(f"           = {exp_arg:.4f}")
term6 = A['A17'] * math.exp(exp_arg)
print(f"  Term6 = A17 * exp({exp_arg:.4f})")
print(f"        = {A['A17']:.2e} * {math.exp(exp_arg):.6f}")
print(f"        = {term6:.2f}\n")

# Total
print("=" * 70)
print("TOTAL MMP CALCULATION")
print("=" * 70)
print(f"Term1 (base + gas)         = {term1:15.2f}")
print(f"Term2 (hydrocarbons)       = {term2:15.2f}")
print(f"Term3 (ratio)              = {term3:15.2f}")
print(f"Term4 (C7+ MW)             = {term4:15.2f}")
print(f"Term5 (oil MW + temp)      = {term5:15.2f}")
print(f"Term6 (exp temp)           = {term6:15.2f}")
print("-" * 70)
total = term1 + term2 + term3 + term4 + term5 + term6
print(f"TOTAL MMP                  = {total:15.2f} psia")
print("=" * 70)

print("\n\n⚠️  CHECK: If MMP is negative or unreasonably large,")
print("verify the equation structure and coefficients against the paper!")
