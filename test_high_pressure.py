"""
Test high-pressure case to verify correction equation
"""

from mmp_calculator import MMPCalculator

calculator = MMPCalculator()

# Create a high-pressure case (should trigger correction at >3500 psia)
# Using higher temperature and heavier oil
oil_comp = {
    'H2S': 0.0,
    'CO2': 3.0,
    'N2': 1.5,
    'C1': 30.0,
    'C2': 12.0,
    'C3': 10.0,
    'C4': 8.0,
    'C5': 6.0,
    'C6': 5.0,
    'C7+': 24.5
}

temp = 320.0  # High temperature
mw_c7 = 280.0  # Heavy C7+
mw_oil = 180.0  # Heavy oil

print("=" * 70)
print("HIGH PRESSURE TEST - CORRECTION EQUATION")
print("=" * 70)

print("\nInput Parameters:")
print(f"  Temperature: {temp}°F")
print(f"  MW C7+: {mw_c7}")
print(f"  MW Oil: {mw_oil}")
print("\n  Composition:")
for comp, val in oil_comp.items():
    if val > 0:
        print(f"    {comp:6s}: {val:6.2f}%")

# Calculate without correction
result_no_corr = calculator.calculate_mmp(oil_comp, temp, mw_c7, mw_oil, 
                                          apply_correction=False)

print(f"\n{'='*70}")
print("RESULTS:")
print(f"{'='*70}")
print(f"\nMMP (Equation 1 only):  {result_no_corr['mmp_eq1']:,.2f} psia")

# Calculate with correction
if result_no_corr['mmp_eq1'] > 3500:
    result_with_corr = calculator.calculate_mmp(oil_comp, temp, mw_c7, mw_oil, 
                                                apply_correction=True)
    print(f"MMP (With Correction):  {result_with_corr['mmp_corrected']:,.2f} psia")
    
    diff = result_with_corr['mmp_corrected'] - result_no_corr['mmp_eq1']
    percent_diff = (diff / result_no_corr['mmp_eq1']) * 100
    
    print(f"\n✓ Correction was applied (MMP > 3500 psia)")
    print(f"  Difference: {diff:+,.2f} psia ({percent_diff:+.2f}%)")
else:
    print("\n✓ No correction needed (MMP ≤ 3500 psia)")

print("=" * 70)
