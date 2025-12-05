"""
GUI Application for MMP Calculator
Based on SPE-200326-PA (Sinha, Dindoruk & Soliman, 2021)
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from mmp_calculator import MMPCalculator
import json
import os


class MMPCalculatorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("CO₂ MMP Calculator - SPE-200326-PA")
        self.root.geometry("900x800")
        
        # Initialize calculator
        self.calculator = MMPCalculator()
        
        # Setup GUI
        self.setup_gui()
        
    def setup_gui(self):
        """Setup the GUI components"""
        # Create main notebook for tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Tab 1: Calculator
        self.calc_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.calc_frame, text='MMP Calculator')
        
        # Tab 2: About/Info
        self.info_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.info_frame, text='About')
        
        # Setup calculator tab
        self.setup_calculator_tab()
        
        # Setup info tab
        self.setup_info_tab()
        
    def setup_calculator_tab(self):
        """Setup the calculator tab"""
        # Create scrollable frame
        canvas = tk.Canvas(self.calc_frame)
        scrollbar = ttk.Scrollbar(self.calc_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Oil Composition Section
        comp_frame = ttk.LabelFrame(scrollable_frame, text="Oil Composition (Mole %)", padding=10)
        comp_frame.grid(row=0, column=0, columnspan=2, sticky='ew', padx=5, pady=5)
        
        # Component entries
        self.component_entries = {}
        components = ['H2S', 'CO2', 'N2', 'C1', 'C2', 'C3', 'C4', 'C5', 'C6', 'C7+']
        
        for i, comp in enumerate(components):
            row = i // 2
            col = (i % 2) * 2
            
            label = ttk.Label(comp_frame, text=f"{comp}:")
            label.grid(row=row, column=col, sticky='w', padx=5, pady=3)
            
            entry = ttk.Entry(comp_frame, width=15)
            entry.grid(row=row, column=col+1, padx=5, pady=3)
            entry.insert(0, "0.0")
            self.component_entries[comp] = entry
        
        # Total composition label
        self.total_label = ttk.Label(comp_frame, text="Total: 0.00%", font=('Arial', 10, 'bold'))
        self.total_label.grid(row=5, column=0, columnspan=4, pady=5)
        
        # Button to calculate total
        calc_total_btn = ttk.Button(comp_frame, text="Calculate Total", command=self.update_total)
        calc_total_btn.grid(row=6, column=0, columnspan=4, pady=5)
        
        # Properties Section
        prop_frame = ttk.LabelFrame(scrollable_frame, text="Properties", padding=10)
        prop_frame.grid(row=1, column=0, columnspan=2, sticky='ew', padx=5, pady=5)
        
        # Temperature
        ttk.Label(prop_frame, text="Reservoir Temperature (°F):").grid(row=0, column=0, sticky='w', padx=5, pady=5)
        self.temp_entry = ttk.Entry(prop_frame, width=15)
        self.temp_entry.grid(row=0, column=1, padx=5, pady=5)
        self.temp_entry.insert(0, "180.0")
        
        # MW C7+
        ttk.Label(prop_frame, text="Molecular Weight C7+:").grid(row=1, column=0, sticky='w', padx=5, pady=5)
        self.mw_c7_entry = ttk.Entry(prop_frame, width=15)
        self.mw_c7_entry.grid(row=1, column=1, padx=5, pady=5)
        self.mw_c7_entry.insert(0, "215.0")
        
        # MW Oil
        ttk.Label(prop_frame, text="Molecular Weight Oil:").grid(row=2, column=0, sticky='w', padx=5, pady=5)
        self.mw_oil_entry = ttk.Entry(prop_frame, width=15)
        self.mw_oil_entry.grid(row=2, column=1, padx=5, pady=5)
        self.mw_oil_entry.insert(0, "142.0")
        
        # Correction option
        self.apply_correction_var = tk.BooleanVar(value=True)
        correction_check = ttk.Checkbutton(prop_frame, text="Apply Correction for MMP > 3500 psia",
                                          variable=self.apply_correction_var)
        correction_check.grid(row=3, column=0, columnspan=2, pady=5)
        
        # Buttons Section
        btn_frame = ttk.Frame(scrollable_frame)
        btn_frame.grid(row=2, column=0, columnspan=2, pady=10)
        
        calc_btn = ttk.Button(btn_frame, text="Calculate MMP", command=self.calculate_mmp, 
                             style='Accent.TButton')
        calc_btn.pack(side='left', padx=5)
        
        clear_btn = ttk.Button(btn_frame, text="Clear All", command=self.clear_inputs)
        clear_btn.pack(side='left', padx=5)
        
        load_btn = ttk.Button(btn_frame, text="Load Example", command=self.load_example)
        load_btn.pack(side='left', padx=5)
        
        # Results Section
        results_frame = ttk.LabelFrame(scrollable_frame, text="Results", padding=10)
        results_frame.grid(row=3, column=0, columnspan=2, sticky='ew', padx=5, pady=5)
        
        self.results_text = scrolledtext.ScrolledText(results_frame, height=10, width=70, 
                                                       font=('Courier', 10))
        self.results_text.pack(fill='both', expand=True)
        
        # Pack canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
    def setup_info_tab(self):
        """Setup the information tab"""
        info_text = scrolledtext.ScrolledText(self.info_frame, wrap=tk.WORD, 
                                              font=('Arial', 10), padx=10, pady=10)
        info_text.pack(fill='both', expand=True)
        
        info_content = """
CO₂ MINIMUM MISCIBILITY PRESSURE (MMP) CALCULATOR
Based on SPE-200326-PA (Sinha, Dindoruk & Soliman, 2021)

═══════════════════════════════════════════════════════════════════

ABOUT THIS CALCULATOR

This application implements the analytical correlation for predicting CO₂ 
Minimum Miscibility Pressure (MMP) presented in the paper:

"New Analytical Correlation for the Prediction of Minimum Miscibility 
Pressure (MMP)" by Sinha, Dindoruk & Soliman, SPE-200326-PA, 2021.

═══════════════════════════════════════════════════════════════════

METHODOLOGY

The calculator uses two main equations:

1. EQUATION 1 (Main MMP Correlation):
   - Linear SVM regression model trained on 230 slimtube measurements
   - Uses oil composition, reservoir temperature, and molecular weights
   - Valid range: 1000-4900 psia
   - Includes 18 coefficients (A₀ to A₁₇)

2. EQUATION 2 (Correction Function):
   - Applied when MMP > 3500 psia
   - Corrects mild bias in high-pressure predictions
   - Uses 5 coefficients (B₀ to B₄)

═══════════════════════════════════════════════════════════════════

INPUT REQUIREMENTS

Oil Composition:
- Mole fractions (%) for: H₂S, CO₂, N₂, C₁, C₂, C₃, C₄, C₅, C₆, C₇⁺
- Total should sum to approximately 100%

Properties:
- Reservoir Temperature (°F)
- Molecular Weight of C7+ fraction
- Molecular Weight of whole oil

═══════════════════════════════════════════════════════════════════

COEFFICIENTS USED

Equation 1 Coefficients (Table 3):
A₀  = -9.10×10³      A₁  = 26.53         A₂  = 4.99
A₃  = -5.36          A₄  = -10.94        A₅  = 29.72
A₆  = 19.62          A₇  = 6.43          A₈  = 2.58
A₉  = -1.99          A₁₀ = 557.98        A₁₁ = 425.09
A₁₂ = 19.33          A₁₃ = -8.86×10⁴     A₁₄ = 1.29×10⁷
A₁₅ = 38.85          A₁₆ = -2.7×10³      A₁₇ = 7.86×10⁴

Correction Coefficients (Table 11):
B₀ = 5.497×10⁻⁶      B₁ = 1.65×10⁴       B₂ = 62.52
B₃ = -3.55×10⁴       B₄ = 3.33×10²

═══════════════════════════════════════════════════════════════════

NOTES

- The correlation was developed using a dataset of 230 experimental 
  slimtube measurements
- Model shows good accuracy across the pressure range tested
- For pressures above 3500 psia, the correction equation is recommended
- Results should be validated against experimental data when available

═══════════════════════════════════════════════════════════════════

REFERENCE

Sinha, S., Dindoruk, B., and Soliman, M. 2021. 
"New Analytical Correlation for the Prediction of Minimum Miscibility 
Pressure (MMP)." 
SPE Journal 26 (04): 2283-2305. 
https://doi.org/10.2118/200326-PA

═══════════════════════════════════════════════════════════════════
"""
        info_text.insert('1.0', info_content)
        info_text.config(state='disabled')
        
    def update_total(self):
        """Update the total composition percentage"""
        total = 0.0
        for entry in self.component_entries.values():
            try:
                value = float(entry.get())
                total += value
            except ValueError:
                pass
        
        # Show normalized value if different from 100%
        if abs(total - 100.0) > 0.01 and total > 0:
            normalized_note = f" → 100% (normalized)"
            self.total_label.config(text=f"Total: {total:.2f}%{normalized_note}")
        else:
            self.total_label.config(text=f"Total: {total:.2f}%")
        
        if abs(total - 100.0) > 5.0 and total > 0:
            self.total_label.config(foreground='orange')  # Will be normalized
        elif total <= 0:
            self.total_label.config(foreground='red')  # Invalid
        else:
            self.total_label.config(foreground='green')  # Good
    
    def get_oil_composition(self):
        """Get oil composition from entries"""
        composition = {}
        for comp, entry in self.component_entries.items():
            try:
                composition[comp] = float(entry.get())
            except ValueError:
                composition[comp] = 0.0
        return composition
    
    def calculate_mmp(self):
        """Calculate MMP and display results"""
        try:
            # Get inputs
            oil_comp = self.get_oil_composition()
            temp = float(self.temp_entry.get())
            mw_c7 = float(self.mw_c7_entry.get())
            mw_oil = float(self.mw_oil_entry.get())
            apply_corr = self.apply_correction_var.get()
            
            # Validate inputs
            is_valid, error_msg = self.calculator.validate_inputs(oil_comp, temp, mw_c7, mw_oil)
            if not is_valid:
                messagebox.showerror("Validation Error", error_msg)
                return
            
            # Calculate MMP
            result = self.calculator.calculate_mmp(oil_comp, temp, mw_c7, mw_oil, 
                                                   apply_correction=apply_corr)
            
            # Display results
            self.display_results(oil_comp, temp, mw_c7, mw_oil, result)
            
        except ValueError as e:
            messagebox.showerror("Input Error", "Please enter valid numeric values")
        except Exception as e:
            messagebox.showerror("Calculation Error", f"An error occurred: {str(e)}")
    
    def display_results(self, oil_comp, temp, mw_c7, mw_oil, result):
        """Display calculation results"""
        self.results_text.delete('1.0', tk.END)
        
        output = "=" * 70 + "\n"
        output += "CO₂ MINIMUM MISCIBILITY PRESSURE (MMP) CALCULATION RESULTS\n"
        output += "=" * 70 + "\n\n"
        
        output += "INPUT PARAMETERS:\n"
        output += "-" * 70 + "\n"
        output += "Oil Composition (Mole %):\n"
        
        total = sum(oil_comp.values())
        for comp, value in oil_comp.items():
            if value > 0:
                output += f"  {comp:6s}: {value:8.2f}%\n"
        
        output += f"  {'Total':6s}: {total:8.2f}%"
        
        # Show normalization info if applied
        if abs(total - 100.0) > 0.01:
            output += f"  (normalized to 100%)\n"
            output += f"\n  ⓘ Compositions automatically normalized for calculation\n"
        else:
            output += "\n"
        
        output += f"\nReservoir Temperature: {temp:.2f} °F\n"
        output += f"MW of C7+ fraction:    {mw_c7:.2f}\n"
        output += f"MW of whole oil:       {mw_oil:.2f}\n\n"
        
        output += "RESULTS:\n"
        output += "-" * 70 + "\n"
        output += f"MMP (Equation 1):      {result['mmp_eq1']:,.2f} psia\n"
        
        if result['correction_applied']:
            output += f"MMP (Corrected):       {result['mmp_corrected']:,.2f} psia\n"
            output += f"\n✓ Correction applied (MMP > 3500 psia)\n"
        else:
            output += f"\n✓ No correction needed (MMP ≤ 3500 psia)\n"
        
        output += "\n" + "=" * 70 + "\n"
        output += "Method: SPE-200326-PA (Sinha, Dindoruk & Soliman, 2021)\n"
        output += "=" * 70 + "\n"
        
        self.results_text.insert('1.0', output)
    
    def clear_inputs(self):
        """Clear all input fields"""
        for entry in self.component_entries.values():
            entry.delete(0, tk.END)
            entry.insert(0, "0.0")
        
        self.temp_entry.delete(0, tk.END)
        self.temp_entry.insert(0, "180.0")
        
        self.mw_c7_entry.delete(0, tk.END)
        self.mw_c7_entry.insert(0, "215.0")
        
        self.mw_oil_entry.delete(0, tk.END)
        self.mw_oil_entry.insert(0, "142.0")
        
        self.results_text.delete('1.0', tk.END)
        self.update_total()
    
    def load_example(self):
        """Load an example case"""
        example = {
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
        
        for comp, value in example.items():
            self.component_entries[comp].delete(0, tk.END)
            self.component_entries[comp].insert(0, str(value))
        
        self.update_total()


def main():
    root = tk.Tk()
    app = MMPCalculatorGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
