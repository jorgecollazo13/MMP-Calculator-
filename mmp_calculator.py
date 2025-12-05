"""
MMP Calculator based on SPE-200326-PA (Sinha, Dindoruk & Soliman, 2021)
Implements the analytical correlation (Eq. 1) and correction function (Eq. 2)
"""

import math


class MMPCalculator:
    """
    Calculate CO2 Minimum Miscibility Pressure (MMP) using the correlation
    from SPE-200326-PA paper.
    """
    
    # Coefficients from Table 3 of the paper (A0 to A17)
    COEFFICIENTS = {
        'A0': -9.10e3,
        'A1': 26.53,
        'A2': 4.99,
        'A3': -5.36,
        'A4': -10.94,
        'A5': 29.72,
        'A6': 19.62,
        'A7': 6.43,
        'A8': 2.58,
        'A9': -1.99,
        'A10': 557.98,
        'A11': 425.09,
        'A12': 19.33,
        'A13': -8.86e4,
        'A14': 1.29e7,
        'A15': 38.85,
        'A16': -2.7e-3,  # NOTE: This is -2.7×10^(-3), not 10^(+3)!
        'A17': 7.86e4
    }
    
    # Coefficients from Table 11 for correction equation (B0 to B4)
    CORRECTION_COEFFICIENTS = {
        'B0': 5.497e-6,      # 5.497×10⁻⁶
        'B1': 1.65e-4,       # 1.65×10⁻⁴ (NOT 10⁴!)
        'B2': 62.52,
        'B3': -3.55e4,       # -3.55×10⁴
        'B4': 3.33e-2        # 3.33×10⁻² (NOT 10²!)
    }
    
    def __init__(self):
        """Initialize the MMP calculator"""
        pass
    
    def calculate_mmp_eq1(self, oil_composition, temperature_F, mw_c7plus, mw_oil, 
                         normalize=True):
        """
        Calculate MMP using Equation 1 from the paper.
        
        Parameters:
        -----------
        oil_composition : dict
            Dictionary with mole fractions (%) for each component:
            - 'H2S', 'CO2', 'N2', 'C1', 'C2', 'C3', 'C4', 'C5', 'C6', 'C7+'
        temperature_F : float
            Reservoir temperature in Fahrenheit
        mw_c7plus : float
            Molecular weight of C7+ fraction
        mw_oil : float
            Molecular weight of whole oil
        normalize : bool
            If True, automatically normalize composition to 100% (default: True)
            
        Returns:
        --------
        float : MMP in psia
        """
        # Extract mole fractions (as percentages)
        x_H2S = oil_composition.get('H2S', 0.0)
        x_CO2 = oil_composition.get('CO2', 0.0)
        x_N2 = oil_composition.get('N2', 0.0)
        x_C1 = oil_composition.get('C1', 0.0)
        x_C2 = oil_composition.get('C2', 0.0)
        x_C3 = oil_composition.get('C3', 0.0)
        x_C4 = oil_composition.get('C4', 0.0)
        x_C5 = oil_composition.get('C5', 0.0)
        x_C6 = oil_composition.get('C6', 0.0)
        x_C7plus = oil_composition.get('C7+', 0.0)
        
        # Normalize composition to 100% if requested
        if normalize:
            total = x_H2S + x_CO2 + x_N2 + x_C1 + x_C2 + x_C3 + x_C4 + x_C5 + x_C6 + x_C7plus
            if total > 0 and abs(total - 100.0) > 0.01:  # Only normalize if not already ~100%
                scale_factor = 100.0 / total
                x_H2S *= scale_factor
                x_CO2 *= scale_factor
                x_N2 *= scale_factor
                x_C1 *= scale_factor
                x_C2 *= scale_factor
                x_C3 *= scale_factor
                x_C4 *= scale_factor
                x_C5 *= scale_factor
                x_C6 *= scale_factor
                x_C7plus *= scale_factor
        
        # Calculate x_C2-6 (sum of C2 through C6)
        x_C2_6 = x_C2 + x_C3 + x_C4 + x_C5 + x_C6
        
        # Get coefficients
        A = self.COEFFICIENTS
        T = temperature_F
        
        # Calculate MMP using Equation 1
        # NOTE: Based on the paper, check if terms should be MULTIPLIED or ADDED
        # The ChatGPT extraction shows + signs, so implementing as addition
        
        # Line 1: A0 + A1*x_H2S^0.8 + A2*x_CO2^1.38 + A3*x_N2 + A4*x_C1^0.7 + A5*x_C2^0.8
        term1 = A['A0']
        term1 += A['A1'] * (x_H2S ** 0.8) if x_H2S > 0 else 0
        term1 += A['A2'] * (x_CO2 ** 1.38) if x_CO2 > 0 else 0
        term1 += A['A3'] * x_N2
        term1 += A['A4'] * (x_C1 ** 0.7) if x_C1 > 0 else 0
        term1 += A['A5'] * (x_C2 ** 0.8) if x_C2 > 0 else 0
        
        # Line 2: A6*x_C3^0.8 + A7*x_C4^0.8 + A8*x_C5 + A9*x_C6 + A10*x_C7+^0.38
        term2 = A['A6'] * (x_C3 ** 0.8) if x_C3 > 0 else 0
        term2 += A['A7'] * (x_C4 ** 0.8) if x_C4 > 0 else 0
        term2 += A['A8'] * x_C5
        term2 += A['A9'] * x_C6
        term2 += A['A10'] * (x_C7plus ** 0.38) if x_C7plus > 0 else 0
        
        # Line 3: A11 * ((1 + x_N2 + x_C1) / (1 + x_CO2 + x_H2S + x_C2-6))^0.63
        numerator = 1 + x_N2 + x_C1
        denominator = 1 + x_CO2 + x_H2S + x_C2_6
        term3 = A['A11'] * ((numerator / denominator) ** 0.63)
        
        # Line 4: A12*MW_C7+^0.9 * [1 + A13*MW_C7+^(-2.8) * (x_C7+/100)^(-1.9)]
        # Note: This is A12 * MW^0.9 * [1 + A13 * MW^(-2.8) * (x/100)^(-1.9)]
        bracket_term = 1 + A['A13'] * (mw_c7plus ** -2.8) * ((x_C7plus / 100) ** -1.9)
        term4 = A['A12'] * (mw_c7plus ** 0.9) * bracket_term
        
        # Line 5: A14*MW_Oil^(-2) + A15*T*(1 + A16*T^0.9)
        # Note: MW_oil has NEGATIVE exponent, and A15 multiplies T*(1 + A16*T^0.9)
        term5 = A['A14'] * (mw_oil ** -2)
        term5 += A['A15'] * T * (1 + A['A16'] * (T ** 0.9))
        
        # Line 6: A17 * exp(8.243/(1 + 0.002177*T) - 10.91)
        exp_arg = 8.243 / (1 + 0.002177 * T) - 10.91
        term6 = A['A17'] * math.exp(exp_arg)
        
        # Sum all terms
        mmp = term1 + term2 + term3 + term4 + term5 + term6
        
        return mmp
    
    def apply_correction_eq2(self, mmp_sl):
        """
        Apply correction equation (Eq. 2) for MMP values above 3500 psia.
        
        Parameters:
        -----------
        mmp_sl : float
            MMP predicted by superlearner model (or Eq. 1) in psia
            
        Returns:
        --------
        float : Corrected MMP in psia
        """
        B = self.CORRECTION_COEFFICIENTS
        
        # Calculate corrected MMP using Equation 2
        mmp_corrected = (B['B0'] * (mmp_sl ** 3) +
                        B['B1'] * (mmp_sl ** 2) +
                        B['B2'] * mmp_sl +
                        B['B3'] +
                        B['B4'] * mmp_sl / (mmp_sl + 1))
        
        return mmp_corrected
    
    def calculate_mmp(self, oil_composition, temperature_F, mw_c7plus, mw_oil, 
                     apply_correction=True, correction_threshold=3500):
        """
        Calculate MMP with optional correction for high pressures.
        
        Parameters:
        -----------
        oil_composition : dict
            Dictionary with mole fractions (%) for each component
        temperature_F : float
            Reservoir temperature in Fahrenheit
        mw_c7plus : float
            Molecular weight of C7+ fraction
        mw_oil : float
            Molecular weight of whole oil
        apply_correction : bool
            Whether to apply correction equation for high pressures (default: True)
        correction_threshold : float
            Pressure threshold for applying correction (default: 3500 psia)
            
        Returns:
        --------
        dict : Dictionary containing:
            - 'mmp_eq1': MMP from Equation 1
            - 'mmp_corrected': Corrected MMP (if applicable)
            - 'correction_applied': Whether correction was applied
        """
        # Calculate base MMP using Equation 1
        mmp_eq1 = self.calculate_mmp_eq1(oil_composition, temperature_F, 
                                         mw_c7plus, mw_oil)
        
        # Apply correction if needed
        correction_applied = False
        mmp_corrected = mmp_eq1
        
        if apply_correction and mmp_eq1 > correction_threshold:
            mmp_corrected = self.apply_correction_eq2(mmp_eq1)
            correction_applied = True
        
        return {
            'mmp_eq1': mmp_eq1,
            'mmp_corrected': mmp_corrected,
            'correction_applied': correction_applied
        }
    
    def validate_inputs(self, oil_composition, temperature_F, mw_c7plus, mw_oil,
                       allow_normalization=True):
        """
        Validate input parameters.
        
        Parameters:
        -----------
        allow_normalization : bool
            If True, compositions that don't sum to 100% are acceptable (will be normalized)
            If False, composition must sum to ~100%
        
        Returns:
        --------
        tuple : (is_valid, error_message)
        """
        errors = []
        
        # Check temperature range
        if not (0 < temperature_F < 500):
            errors.append("Temperature should be between 0 and 500°F")
        
        # Check molecular weights
        if mw_c7plus <= 0:
            errors.append("MW of C7+ must be positive")
        if mw_oil <= 0:
            errors.append("MW of oil must be positive")
        
        # Check composition sums to reasonable value
        total = sum(oil_composition.values())
        
        if allow_normalization:
            # Allow any positive total - it will be normalized
            if total <= 0:
                errors.append(f"Total composition must be positive (got {total:.2f}%)")
        else:
            # Strict check - must be close to 100%
            if not (90 < total < 110):
                errors.append(f"Total composition should be ~100%, got {total:.2f}%")
        
        # Check individual components are non-negative
        for component, value in oil_composition.items():
            if value < 0:
                errors.append(f"{component} mole fraction cannot be negative")
        
        if errors:
            return False, "; ".join(errors)
        
        return True, ""


# Example usage
if __name__ == "__main__":
    calculator = MMPCalculator()
    
    # Example oil composition (mole fractions in %)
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
    
    # Example parameters
    temp = 180.0  # °F
    mw_c7 = 215.0
    mw_oil = 142.0
    
    # Validate inputs
    is_valid, error_msg = calculator.validate_inputs(oil_comp, temp, mw_c7, mw_oil)
    if not is_valid:
        print(f"Validation Error: {error_msg}")
    else:
        # Calculate MMP
        result = calculator.calculate_mmp(oil_comp, temp, mw_c7, mw_oil)
        
        print("=" * 60)
        print("MMP Calculation Results")
        print("=" * 60)
        print(f"MMP (Eq. 1):        {result['mmp_eq1']:.2f} psia")
        if result['correction_applied']:
            print(f"MMP (Corrected):    {result['mmp_corrected']:.2f} psia")
            print("Note: Correction applied (MMP > 3500 psia)")
        else:
            print("Note: No correction applied (MMP ≤ 3500 psia)")
        print("=" * 60)
