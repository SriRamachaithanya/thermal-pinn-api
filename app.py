"""
Flask REST API for Thermal Resistance Model

Provides a simple HTTP interface to the analytical thermal model.
Exposes endpoints for thermal prediction with customizable parameters.

Endpoints:
    GET /
        Health check
    
    GET /predict
        Predict junction temperature
        Query parameters: Q, T_ambient, h
        Returns: JSON with R_total and T_junction

    GET /full-analysis
        Return complete thermal breakdown (resistances, temperatures)

Example usage:
    curl "http://localhost:5000/predict?Q=150&T_ambient=25&h=40"
"""

from flask import Flask, jsonify, request
from analytical_model import ThermalResistanceModel, predict_junction_temperature

app = Flask(__name__)


@app.route('/', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({
        'status': 'online',
        'service': 'Thermal Model API',
        'version': '1.0.0',
        'endpoints': {
            'health': 'GET /',
            'predict': 'GET /predict',
            'full_analysis': 'GET /full-analysis'
        }
    }), 200


@app.route('/predict', methods=['GET'])
def predict():
    """
    Predict junction temperature with optional parameter overrides.
    
    Query Parameters:
        Q (float): Power dissipation [W] - default: 150.0
        T_ambient (float): Ambient temperature [°C] - default: 25.0
        h (float): Convection coefficient [W/m²·K] - default: 40.0
    
    Returns:
        JSON: {
            'Q': power dissipation [W],
            'T_ambient': ambient temperature [°C],
            'h': convection coefficient [W/m²·K],
            'R_total': total thermal resistance [°C/W],
            'T_junction': predicted junction temperature [°C],
            'status': 'ACCEPTABLE' or 'WARNING'
        }
    """
    try:
        # Parse query parameters
        Q = request.args.get('Q', default=None, type=float)
        T_ambient = request.args.get('T_ambient', default=None, type=float)
        h = request.args.get('h', default=None, type=float)
        
        # Validate parameter ranges
        if Q is not None and Q <= 0:
            return jsonify({'error': 'Q must be positive'}), 400
        if h is not None and h <= 0:
            return jsonify({'error': 'h must be positive'}), 400
        
        # Build overrides
        overrides = {}
        if Q is not None:
            overrides['Q'] = Q
        if T_ambient is not None:
            overrides['T_ambient'] = T_ambient
        if h is not None:
            overrides['h'] = h
        
        # Create model and get predictions
        model = ThermalResistanceModel(**overrides)
        R_total = model.compute_R_total()
        T_junction = model.compute_T_junction()
        
        # Determine status
        status = 'ACCEPTABLE' if T_junction < 100 else 'WARNING'
        
        return jsonify({
            'Q': model.params['Q'],
            'T_ambient': model.params['T_ambient'],
            'h': model.params['h'],
            'R_total': round(R_total, 6),
            'T_junction': round(T_junction, 2),
            'status': status,
        }), 200
    
    except ValueError as e:
        return jsonify({'error': f'Invalid parameter: {str(e)}'}), 400
    except Exception as e:
        return jsonify({'error': f'Internal error: {str(e)}'}), 500


@app.route('/full-analysis', methods=['GET'])
def full_analysis():
    """
    Return complete thermal analysis breakdown.
    
    Query Parameters:
        Q (float): Power dissipation [W] - default: 150.0
        T_ambient (float): Ambient temperature [°C] - default: 25.0
        h (float): Convection coefficient [W/m²·K] - default: 40.0
    
    Returns:
        JSON: Complete analysis including all resistances, temperatures, and parameters
    """
    try:
        # Parse query parameters
        Q = request.args.get('Q', default=None, type=float)
        T_ambient = request.args.get('T_ambient', default=None, type=float)
        h = request.args.get('h', default=None, type=float)
        
        # Build overrides
        overrides = {}
        if Q is not None:
            overrides['Q'] = Q
        if T_ambient is not None:
            overrides['T_ambient'] = T_ambient
        if h is not None:
            overrides['h'] = h
        
        # Create model and get analysis
        model = ThermalResistanceModel(**overrides)
        analysis = model.get_full_analysis()
        
        # Round numeric values for JSON serialization
        analysis['resistances'] = {
            k: round(v, 6) for k, v in analysis['resistances'].items()
        }
        analysis['temperatures'] = {
            k: round(v, 2) for k, v in analysis['temperatures'].items()
        }
        analysis['parameters'] = {
            k: round(v, 6) if isinstance(v, float) else v
            for k, v in analysis['parameters'].items()
        }
        
        return jsonify(analysis), 200
    
    except Exception as e:
        return jsonify({'error': f'Internal error: {str(e)}'}), 500


@app.errorhandler(404)
def not_found(e):
    """Handle 404 errors."""
    return jsonify({
        'error': 'Endpoint not found',
        'available_endpoints': [
            'GET /',
            'GET /predict',
            'GET /full-analysis'
        ]
    }), 404


@app.errorhandler(500)
def internal_error(e):
    """Handle 500 errors."""
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    print("\n" + "="*70)
    print("THERMAL MODEL API - STARTING SERVER")
    print("="*70)
    print("\nAvailable endpoints:")
    print("  GET http://localhost:5000/")
    print("  GET http://localhost:5000/predict")
    print("  GET http://localhost:5000/full-analysis")
    print("\nExample requests:")
    print('  curl "http://localhost:5000/predict?Q=150&T_ambient=25&h=40"')
    print('  curl "http://localhost:5000/full-analysis"')
    print("\nPress Ctrl+C to stop the server\n")
    print("="*70 + "\n")
    
    app.run(debug=True, host='localhost', port=5000)
