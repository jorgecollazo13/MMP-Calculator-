"""
Test extreme case to trigger correction
"""

from mmp_calculator import MMPCalculator

calculator = MMPCalculator()

# Extreme case - very high temperature and heavy components
oil_comp = {
    'H2S': 0.0,
    'CO2': 5.0,
    'N2': 2.0,
    'C1': 20.0,
    'C2': 15.0,
    'C3': 13.0,
    'C4': 11.0,
    'C5': 9.0,
    'C6': 7.0,
    'C7+': 18.0
}

temp = 400.0  # Very high temperature
mw_c7 = 340.0  # Very heavy C7+
mw_oil = 220.0  # Very heavy oil

print("Testing extreme case to trigger correction equation...")
result = calculator.calculate_mmp(oil_comp, temp, mw_c7, mw_oil, True)

print(f"\nMMP (Eq. 1): {result['mmp_eq1']:.2f} psia")
if result['correction_applied']:
    print(f"MMP (Corrected): {result['mmp_corrected']:.2f} psia")
    print("✓ Correction applied!")
else:
    print("No correction (MMP ≤ 3500 psia)")
