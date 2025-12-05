"""
Debug what happens with very low composition totals
"""

from mmp_calculator import MMPCalculator

calculator = MMPCalculator()

# Your composition (35.63%)
oil_low = {
    'H2S': 0.0,
    'CO2': 0.0,
    'N2': 0.0,
    'C1': 0.0,    # ← Missing!
    'C2': 4.5,
    'C3': 4.5,
    'C4': 4.5,
    'C5': 4.5,
    'C6': 4.5,
    'C7+': 13.13
}

total = sum(oil_low.values())
print(f"Original total: {total}%")
print("\nNormalized composition:")

# Show what normalization does
scale = 100.0 / total
for comp, val in oil_low.items():
    normalized = val * scale
    if normalized > 0:
        print(f"  {comp}: {val}% → {normalized:.2f}%")

print("\n" + "="*60)
print("The problem:")
print("="*60)
print("After normalization, you have:")
print("  C1 (methane) = 0%  ← Should be ~40%!")
print("  C2-C6 = ~12.6% each  ← Way too high!")
print("  C7+ = ~36.9%  ← Too high!")
print("\nThis creates an unrealistic oil with:")
print("  - No light ends (C1)")
print("  - Too much heavy ends (C7+)")
print("  - Unrealistic ratios")
print("\nResult: Negative MMP (unphysical)")

result = calculator.calculate_mmp(oil_low, 71, 4.75, 62.40)
print(f"\nMMP: {result['mmp_eq1']:.2f} psia")
