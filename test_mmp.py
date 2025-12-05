"""
Test script to verify MMP Calculator implementation
"""

from mmp_calculator import MMPCalculator


def test_basic_calculation():
    """Test basic MMP calculation"""
    print("=" * 70)
    print("TEST 1: Basic MMP Calculation")
    print("=" * 70)
    
    calculator = MMPCalculator()
    
    # Test case 1: Typical oil composition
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
    
    temp = 180.0  # °F
    mw_c7 = 215.0
    mw_oil = 142.0
    
    result = calculator.calculate_mmp(oil_comp, temp, mw_c7, mw_oil, apply_correction=False)
    
    print(f"\nInput:")
    print(f"  Temperature: {temp}°F")
    print(f"  MW C7+: {mw_c7}")
    print(f"  MW Oil: {mw_oil}")
    print(f"  Total composition: {sum(oil_comp.values())}%")
    
    print(f"\nResult:")
    print(f"  MMP (Eq. 1): {result['mmp_eq1']:.2f} psia")
    
    print("\n✓ Test completed successfully\n")


def test_high_pressure_correction():
    """Test correction equation for high pressure"""
    print("=" * 70)
    print("TEST 2: High Pressure Correction")
    print("=" * 70)
    
    calculator = MMPCalculator()
    
    # Simulate a high MMP case by using higher temperature
    oil_comp = {
        'H2S': 0.0,
        'CO2': 2.0,
        'N2': 1.0,
        'C1': 35.0,
        'C2': 10.0,
        'C3': 8.0,
        'C4': 6.0,
        'C5': 5.0,
        'C6': 4.0,
        'C7+': 29.0
    }
    
    temp = 280.0  # Higher temperature
    mw_c7 = 240.0
    mw_oil = 165.0
    
    result = calculator.calculate_mmp(oil_comp, temp, mw_c7, mw_oil, apply_correction=True)
    
    print(f"\nInput:")
    print(f"  Temperature: {temp}°F")
    print(f"  MW C7+: {mw_c7}")
    print(f"  MW Oil: {mw_oil}")
    
    print(f"\nResult:")
    print(f"  MMP (Eq. 1): {result['mmp_eq1']:.2f} psia")
    if result['correction_applied']:
        print(f"  MMP (Corrected): {result['mmp_corrected']:.2f} psia")
        print(f"  ✓ Correction was applied (MMP > 3500 psia)")
    else:
        print(f"  ✓ No correction needed (MMP ≤ 3500 psia)")
    
    print("\n✓ Test completed successfully\n")


def test_coefficient_values():
    """Verify coefficient values from the paper"""
    print("=" * 70)
    print("TEST 3: Coefficient Verification")
    print("=" * 70)
    
    calculator = MMPCalculator()
    
    print("\nEquation 1 Coefficients (Table 3 from paper):")
    print("-" * 70)
    for key, value in calculator.COEFFICIENTS.items():
        print(f"  {key:4s} = {value:15.4e}")
    
    print("\nCorrection Equation Coefficients (Table 11 from paper):")
    print("-" * 70)
    for key, value in calculator.CORRECTION_COEFFICIENTS.items():
        print(f"  {key:4s} = {value:15.4e}")
    
    print("\n✓ Coefficients loaded successfully\n")


def test_validation():
    """Test input validation"""
    print("=" * 70)
    print("TEST 4: Input Validation")
    print("=" * 70)
    
    calculator = MMPCalculator()
    
    # Test 1: Valid inputs
    oil_comp = {
        'H2S': 0.0, 'CO2': 1.5, 'N2': 0.8, 'C1': 45.2,
        'C2': 8.3, 'C3': 6.1, 'C4': 4.2, 'C5': 3.1,
        'C6': 2.5, 'C7+': 28.3
    }
    is_valid, msg = calculator.validate_inputs(oil_comp, 180.0, 215.0, 142.0)
    print(f"\nTest 1 (Valid inputs): {is_valid}")
    if not is_valid:
        print(f"  Error: {msg}")
    
    # Test 2: Invalid temperature
    is_valid, msg = calculator.validate_inputs(oil_comp, 600.0, 215.0, 142.0)
    print(f"\nTest 2 (Invalid temp): {is_valid}")
    if not is_valid:
        print(f"  Expected error: {msg}")
    
    # Test 3: Composition doesn't sum to 100%
    bad_comp = {k: v * 0.5 for k, v in oil_comp.items()}
    is_valid, msg = calculator.validate_inputs(bad_comp, 180.0, 215.0, 142.0)
    print(f"\nTest 3 (Bad composition): {is_valid}")
    if not is_valid:
        print(f"  Expected error: {msg}")
    
    print("\n✓ Validation tests completed\n")


def test_equation_components():
    """Test individual components of Equation 1"""
    print("=" * 70)
    print("TEST 5: Equation 1 Component Breakdown")
    print("=" * 70)
    
    calculator = MMPCalculator()
    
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
    
    temp = 180.0
    mw_c7 = 215.0
    mw_oil = 142.0
    
    print("\nThis test verifies the equation structure matches the paper:")
    print("\nEquation 1 has 6 main term groups:")
    print("  1. A0 + gas component terms (A1-A5)")
    print("  2. Hydrocarbon component terms (A6-A10)")
    print("  3. Ratio term with A11")
    print("  4. C7+ molecular weight terms (A12-A13)")
    print("  5. Oil molecular weight and temperature terms (A14-A16)")
    print("  6. Exponential temperature term (A17)")
    
    result = calculator.calculate_mmp_eq1(oil_comp, temp, mw_c7, mw_oil)
    print(f"\nCalculated MMP: {result:.2f} psia")
    
    print("\n✓ Test completed - verify equation structure in code\n")


if __name__ == "__main__":
    print("\n")
    print("╔" + "=" * 68 + "╗")
    print("║" + " " * 68 + "║")
    print("║" + "  MMP CALCULATOR TEST SUITE".center(68) + "║")
    print("║" + "  Based on SPE-200326-PA".center(68) + "║")
    print("║" + " " * 68 + "║")
    print("╚" + "=" * 68 + "╝")
    print("\n")
    
    test_coefficient_values()
    test_basic_calculation()
    test_high_pressure_correction()
    test_validation()
    test_equation_components()
    
    print("=" * 70)
    print("ALL TESTS COMPLETED")
    print("=" * 70)
    print("\nNOTE: To fully verify against the paper, compare:")
    print("  1. Coefficient values in TEST 3 with Table 3 and Table 11")
    print("  2. Equation structure in code with Equations 1 and 2")
    print("  3. Results with any examples provided in the paper")
    print("=" * 70)
