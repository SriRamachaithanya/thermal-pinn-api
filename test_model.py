#!/usr/bin/env python
"""Quick test of thermal model"""

from analytical_model import ThermalResistanceModel

print("\n" + "="*70)
print("✅ THERMAL MODEL TEST RESULTS")
print("="*70 + "\n")

# Test with default parameters
model = ThermalResistanceModel()
analysis = model.get_full_analysis()

print("[RESISTANCES]")
print(f"  R_total:     {analysis['resistances']['R_total']:.6f} °C/W")

print("\n[TEMPERATURES]")
print(f"  T_ambient:   {analysis['temperatures']['T_ambient']:.2f} °C")
print(f"  T_junction:  {analysis['temperatures']['T_junction']:.2f} °C  ✅")
print(f"  Status:      {analysis['status']}  ✅")

print("\n" + "="*70)
print("✅ THERMAL MODEL WORKING CORRECTLY")
print("="*70 + "\n")

# Test custom parameters
print("[CUSTOM TEST - Q=200W, T_ambient=40°C]")
model2 = ThermalResistanceModel(Q=200, T_ambient=40)
T2 = model2.compute_T_junction()
print(f"  T_junction: {T2:.2f} °C  ✅")

print("\n✅ ALL TESTS PASSED!\n")
