"""
Analytical Thermal Resistance Model for Processor Heat Sink System

This module provides a clean, reusable interface to compute junction temperature
using the validated one-dimensional thermal resistance network approach.

Physics Foundation:
    Heat flow path: Junction → Case → TIM → Heat Sink Base → Convection → Ambient
    Governing equation: T_junction = T_ambient + Q × R_total
    All resistances in series: R_total = R_jc + R_TIM + R_cond + R_conv

Reference: Processor Heat Sink Thermal Analysis Assessment (Jan 2026)
"""


class ThermalResistanceModel:
    """
    Analytical thermal resistance model for processor heat sink system.
    
    This class encapsulates the steady-state thermal analysis and provides
    methods for junction temperature prediction with customizable parameters.
    """
    
    # Reference parameters (from validated design)
    DEFAULT_PARAMS = {
        'Q': 150.0,              # Power dissipation [W]
        'T_ambient': 25.0,       # Ambient temperature [°C]
        'R_jc': 0.1,             # Junction-to-case resistance [°C/W]
        'k_TIM': 4.0,            # TIM thermal conductivity [W/m·K]
        't_TIM': 0.0001,         # TIM thickness [m]
        'A_die': 0.002363,       # Die contact area [m²]
        'k_Al': 167.0,           # Aluminum thermal conductivity [W/m·K]
        't_base': 0.0025,        # Heat sink base thickness [m]
        'h': 40.0,               # Convection coefficient [W/m²·K]
        'A_total': 0.0968,       # Total convection area [m²]
    }
    
    def __init__(self, **kwargs):
        """
        Initialize thermal model with optional parameter overrides.
        
        Args:
            **kwargs: Override default parameters (Q, T_ambient, h, etc.)
        """
        self.params = self.DEFAULT_PARAMS.copy()
        self.params.update(kwargs)
    
    def compute_R_TIM(self):
        """Compute thermal interface material resistance."""
        return self.params['t_TIM'] / (self.params['k_TIM'] * self.params['A_die'])
    
    def compute_R_cond(self):
        """Compute heat sink base conduction resistance."""
        return self.params['t_base'] / (self.params['k_Al'] * self.params['A_die'])
    
    def compute_R_conv(self):
        """Compute convection resistance."""
        return 1.0 / (self.params['h'] * self.params['A_total'])
    
    def compute_R_hs(self):
        """Compute total heat sink resistance (conduction + convection)."""
        R_cond = self.compute_R_cond()
        R_conv = self.compute_R_conv()
        return R_cond + R_conv
    
    def compute_R_total(self):
        """Compute total thermal resistance from junction to ambient."""
        R_jc = self.params['R_jc']
        R_TIM = self.compute_R_TIM()
        R_hs = self.compute_R_hs()
        return R_jc + R_TIM + R_hs
    
    def compute_T_junction(self):
        """Compute junction temperature under steady-state conditions."""
        Q = self.params['Q']
        T_ambient = self.params['T_ambient']
        R_total = self.compute_R_total()
        return T_ambient + Q * R_total
    
    def get_full_analysis(self):
        """
        Return complete thermal analysis breakdown.
        
        Returns:
            dict: All resistances, temperatures, and intermediate values
        """
        R_TIM = self.compute_R_TIM()
        R_cond = self.compute_R_cond()
        R_conv = self.compute_R_conv()
        R_hs = R_cond + R_conv
        R_total = self.compute_R_total()
        T_junction = self.compute_T_junction()
        
        return {
            'parameters': self.params.copy(),
            'resistances': {
                'R_jc': self.params['R_jc'],
                'R_TIM': R_TIM,
                'R_cond': R_cond,
                'R_conv': R_conv,
                'R_hs': R_hs,
                'R_total': R_total,
            },
            'temperatures': {
                'T_ambient': self.params['T_ambient'],
                'T_junction': T_junction,
                'T_rise': T_junction - self.params['T_ambient'],
            },
            'status': 'ACCEPTABLE' if T_junction < 100 else 'WARNING',
        }


def predict_junction_temperature(Q=None, T_ambient=None, h=None, **kwargs):
    """
    Convenience function for quick thermal predictions.
    
    Args:
        Q (float, optional): Power dissipation [W]
        T_ambient (float, optional): Ambient temperature [°C]
        h (float, optional): Convection coefficient [W/m²·K]
        **kwargs: Additional parameter overrides
    
    Returns:
        float: Predicted junction temperature [°C]
    """
    overrides = {}
    if Q is not None:
        overrides['Q'] = Q
    if T_ambient is not None:
        overrides['T_ambient'] = T_ambient
    if h is not None:
        overrides['h'] = h
    overrides.update(kwargs)
    
    model = ThermalResistanceModel(**overrides)
    return model.compute_T_junction()


# Reference prediction for validation
if __name__ == "__main__":
    print("\n" + "="*70)
    print("REFERENCE ANALYTICAL MODEL VALIDATION")
    print("="*70)
    
    model = ThermalResistanceModel()
    analysis = model.get_full_analysis()
    
    print("\n[RESISTANCES]")
    for name, value in analysis['resistances'].items():
        print(f"  {name:12s}: {value:.6f} °C/W")
    
    print("\n[TEMPERATURES]")
    for name, value in analysis['temperatures'].items():
        print(f"  {name:12s}: {value:.2f} °C")
    
    print(f"\n[STATUS]: {analysis['status']}")
    print("="*70 + "\n")
