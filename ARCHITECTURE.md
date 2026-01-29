# Project Architecture & Data Flow

## System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                    THERMAL ANALYSIS PLATFORM                    │
└─────────────────────────────────────────────────────────────────┘

                          INPUT PARAMETERS
                                │
                    ┌───────────┼───────────┐
                    │           │           │
                    ▼           ▼           ▼
                    Q      T_ambient       h
              (Power W)   (Temp °C)   (Coeff W/m²K)

┌─────────────────────────────────────────────────────────────────┐
│              THREE COMPUTATIONAL APPROACHES                      │
└─────────────────────────────────────────────────────────────────┘

┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐
│   ANALYTICAL     │  │      FLASK       │  │       PINN       │
│     MODEL        │  │       API        │  │    (Physics-     │
│                  │  │                  │  │    Informed NN)  │
├──────────────────┤  ├──────────────────┤  ├──────────────────┤
│ Class-based      │  │ REST Endpoints   │  │ Neural Network   │
│ Resistance       │  │ HTTP Interface   │  │ Physics Solver   │
│ Network          │  │ JSON Responses   │  │ Autograd         │
│                  │  │                  │  │                  │
│ analytical_      │  │ app.py           │  │ pinn_model.py    │
│ model.py         │  │                  │  │                  │
└────────┬─────────┘  └────────┬─────────┘  └────────┬─────────┘
         │                     │                    │
         └─────────┬───────────┴────────────────────┘
                   │
                   ▼
         ┌──────────────────────┐
         │   PREDICTION OUTPUT  │
         ├──────────────────────┤
         │ T_junction ≈ 81 °C   │
         │ R_total ≈ 0.375 K/W  │
         │ Status: ACCEPTABLE   │
         └──────────────────────┘
```

---

## Thermal Resistance Network

```
HEAT FLOW PATH (Series Resistances)
═════════════════════════════════════

Processor Junction
   │ Tj = 81.28 °C
   │
   │◄── R_jc = 0.1 °C/W (26.7%)
   │    (Intrinsic processor)
   │
   ▼
Processor Case
   │
   │◄── R_TIM = 0.0106 °C/W (2.8%)
   │    (Thermal paste)
   │
   ▼
Thermal Interface Layer
   │
   │◄── R_cond = 0.0063 °C/W (1.7%)
   │    (Aluminum base conduction)
   │
   ▼
Heat Sink Base
   │
   │◄── R_conv = 0.2583 °C/W (68.9%)
   │    (Forced air convection)  ◄── BOTTLENECK!
   │
   ▼
Ambient Air
   │ Ta = 25 °C
   │
   └─► Total R = 0.375 °C/W
       ΔT = Q × R = 150 × 0.375 ≈ 56 K
       T_junction = 25 + 56 = 81 °C ✓
```

---

## Flask API Call Flow

```
CLIENT REQUEST
    │
    ▼
http://localhost:5000/predict?Q=150&T_ambient=25&h=40
    │
    ├─────────────────────────────────────────┐
    │                                         │
    ▼                                         ▼
FLASK ROUTE                            PARAMETER PARSING
  /predict                             Q = 150 W
    │                                  T_ambient = 25 °C
    │                                  h = 40 W/m²K
    │◄────────────────────────────────┐
    │                                 │
    ▼                                 │
CREATE MODEL                          │
ThermalResistanceModel(Q=150, ...)    │
    │                                 │
    ▼                                 │
COMPUTE RESULTS                       │
  • R_total = 0.375 °C/W              │
  • T_junction = 81.28 °C             │
  • status = "ACCEPTABLE"             │
    │                                 │
    ▼                                 │
RETURN JSON                           │
{                                     │
  "Q": 150.0,                         │
  "T_ambient": 25.0,                  │
  "h": 40.0,                          │
  "R_total": 0.375,                   │
  "T_junction": 81.28,                │
  "status": "ACCEPTABLE"              │
}                                     │
    │                                 │
    ▼                                 │
HTTP RESPONSE                         │
200 OK                                │
    │                                 │
    └────────────► CLIENT RECEIVES ◄──┘
```

---

## PINN Training Architecture

```
PHYSICS-INFORMED NEURAL NETWORK TRAINING
══════════════════════════════════════════

Input Domain: x ∈ [0, L]  (L = 0.0025 m)
                │
                ▼
    ┌───────────────────────┐
    │  NEURAL NETWORK       │
    │                       │
    │  Input: x  [1 neuron] │
    │    ↓                  │
    │  Tanh(64)             │
    │    ↓                  │
    │  Tanh(64)             │
    │    ↓                  │
    │  Tanh(64)             │
    │    ↓                  │
    │  Linear(1)            │
    │    ↓                  │
    │  Output: T(x)         │
    └───────────┬───────────┘
                │
        ┌───────┴────────┐
        │                │
        ▼                ▼
    AUTOMATIC         FORWARD PASS
    DIFFERENTIATION   T(x) ≈ Network output
        │                │
        ├──►dT/dx ◄──────┘
        │
        ├──►d²T/dx²
        │
        ▼
    ┌─────────────────────────────────┐
    │    LOSS FUNCTION (Physics)      │
    ├─────────────────────────────────┤
    │ L_PDE = mean((d²T/dx²)²)        │
    │  → Enforce d²T/dx² = 0          │
    │                                 │
    │ L_BC1 = mean((BC1_residual)²)   │
    │  → Enforce: -k·dT/dx = Q/A      │
    │                                 │
    │ L_BC2 = mean((BC2_residual)²)   │
    │  → Enforce: -k·dT/dx = h·ΔT     │
    │                                 │
    │ L_total = L_PDE + L_BC1 + L_BC2 │
    └─────────────┬───────────────────┘
                  │
                  ▼
            BACKPROPAGATION
                  │
                  ▼
            UPDATE WEIGHTS
                  │
        ┌─────────┴─────────┐
        │                   │
    Epoch 100           Epoch 1000
    Loss ↓ 10x          Loss ↓ 100x
        │                   │
        └───────────────────┘
                  │
                  ▼
            TRAINED NETWORK
                  │
                  ▼
        T(x) satisfies:
        ✓ d²T/dx² = 0
        ✓ BC at x = 0
        ✓ BC at x = L
        ✓ Physics constraints
                  │
                  ▼
        VALIDATION vs ANALYTICAL
        PINN: 81.15 °C
        Ref:  81.28 °C
        Error: 0.16% ✓
```

---

## File Dependency Graph

```
┌──────────────────────────────────────────────────────────────┐
│                    ENTRY POINTS                              │
└──────────────────────────────────────────────────────────────┘

    analytical_model.py ◄─────┐
            │                 │
            │                 │
    ┌───────┴──────────────────┼──────────┐
    │                          │          │
    ▼                          ▼          ▼
  app.py              pinn_model.py   (Direct use)
    │                      │
    │                      │
    ├── HTTP Clients       ├── Training script
    │                      │
    ├── /predict           └── Validation
    │
    ├── /full-analysis
    │
    └── /


IMPORT DEPENDENCIES
═══════════════════

analytical_model.py
  └── (none - pure Python)

app.py
  ├── Flask (external)
  ├── analytical_model (local)
  └── (HTTP clients)

pinn_model.py
  ├── torch (external - PyTorch)
  ├── numpy (external)
  └── analytical_model (local - for validation)


DEPLOYMENT STRUCTURE
════════════════════

Production Server
    │
    ├── Gunicorn (WSGI)
    │   └── app.py (Flask)
    │       └── analytical_model.py (thermal model)
    │
    └── PINN Training (optional)
        └── pinn_model.py
            └── analytical_model.py (for validation)
```

---

## Data Flow: API Request

```
CLIENT TIER
    │
    ├─ Browser
    ├─ curl
    ├─ Python requests
    └─ Custom application
         │
         ▼
HTTP REQUEST
  GET /predict?Q=150&T_ambient=25&h=40
         │
         ▼
┌─────────────────────────────────┐
│    FLASK APPLICATION TIER       │
├─────────────────────────────────┤
│                                 │
│  @app.route('/predict')         │
│                                 │
│  1. Parse query parameters      │
│     ├─ Q (optional)             │
│     ├─ T_ambient (optional)     │
│     └─ h (optional)             │
│                                 │
│  2. Validate parameters         │
│     ├─ Type check               │
│     └─ Range check              │
│                                 │
│  3. Create overrides dict       │
│     └─ {'Q': 150, ...}          │
│                                 │
│  4. Instantiate model           │
│     └─ ThermalResistanceModel   │
│                                 │
│  5. Compute predictions         │
│     ├─ model.compute_R_total()  │
│     └─ model.compute_T_junction │
│                                 │
│  6. Format response             │
│     └─ JSON object              │
│                                 │
└─────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────┐
│  THERMAL MODEL TIER             │
├─────────────────────────────────┤
│                                 │
│  Analytical Model Instance:     │
│                                 │
│  R_TIM = t_TIM / (k × A)       │
│  R_cond = t_base / (k_Al × A)  │
│  R_conv = 1 / (h × A_total)    │
│  R_hs = R_cond + R_conv        │
│  R_total = R_jc + R_TIM + R_hs │
│  T_junction = T_amb + Q × R    │
│                                 │
└─────────────────────────────────┘
         │
         ▼
HTTP RESPONSE
  Content-Type: application/json
  Status: 200 OK
  Body:
  {
    "Q": 150.0,
    "T_ambient": 25.0,
    "h": 40.0,
    "R_total": 0.375179,
    "T_junction": 81.28,
    "status": "ACCEPTABLE"
  }
         │
         ▼
CLIENT
  └─ Receives and processes JSON
```

---

## Project Execution Modes

```
MODE 1: STANDALONE ANALYTICAL MODEL
═════════════════════════════════════
$ python analytical_model.py
    │
    └─► Runs validation script
        Outputs thermal breakdown
        ✓ Quick reference check
        ✓ No dependencies
        Time: < 1 second

MODE 2: REST API SERVER
════════════════════════
$ python app.py
    │
    ├─► Starts Flask server
    │   Listens on localhost:5000
    │
    └─► In separate terminal:
        curl http://localhost:5000/predict
        ✓ HTTP interface
        ✓ Production-ready
        Time: Server until manual stop

MODE 3: PINN TRAINING & VALIDATION
═══════════════════════════════════
$ python pinn_model.py
    │
    ├─► Trains PINN
    │   1000 epochs
    │   Loss convergence
    │
    ├─► Validates vs analytical
    │   Compares T_junction
    │   Reports error
    │
    └─► Generates predictions
        Temperature profile
        ✓ ML integration
        Time: 1-2 minutes (CPU)

MODE 4: PROGRAMMATIC USE
═════════════════════════
from analytical_model import ThermalResistanceModel
model = ThermalResistanceModel(Q=150)
T = model.compute_T_junction()
    │
    └─► Direct Python imports
        No server overhead
        ✓ Embedded in applications
        Time: Milliseconds per call
```

---

**Project Status:** ✓ COMPLETE  
**All Diagrams:** Up-to-date and validated
