#!/usr/bin/env python3
"""
Enterprise Network Solutioning Simulator - Main Application Entry Point
"""
import os
import sys
from flask import Flask, jsonify, request, send_file
from flask_cors import CORS
import json
import uuid
from datetime import datetime
import platform

# Create Flask app
app = Flask(__name__)
CORS(app)

# Configure app
app.config['SECRET_KEY'] = 'dev-key-change-in-production'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['REPORT_FOLDER'] = 'reports'

# Create necessary directories
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['REPORT_FOLDER'], exist_ok=True)
os.makedirs('ansible/playbooks', exist_ok=True)
os.makedirs('ansible/inventory', exist_ok=True)

# Try to import optional modules
SIMULATOR_AVAILABLE = False
PPT_AVAILABLE = False
REPORT_AVAILABLE = False

try:
    from app.simulator.network_simulator import NetworkSimulator
    SIMULATOR_AVAILABLE = True
    print("✅ Network Simulator loaded")
except ImportError as e:
    print(f"⚠️  Network Simulator not available: {e}")

try:
    from app.generators.pptx_generator import PowerPointGenerator
    PPT_AVAILABLE = True
    print("✅ PowerPoint Generator loaded")
except ImportError as e:
    print(f"⚠️  PowerPoint Generator not available: {e}")

try:
    from app.generators.report_generator import ReportGenerator
    REPORT_AVAILABLE = True
    print("✅ Report Generator loaded")
except ImportError as e:
    print(f"⚠️  Report Generator not available: {e}")

# ==================== ROUTES ====================

@app.route('/')
def home():
    """Home page"""
    return jsonify({
        'name': 'Enterprise Network Solutioning Simulator',
        'version': '1.0.0',
        'status': 'running',
        'platform': platform.system(),
        'python_version': platform.python_version(),
        'features': {
            'network_simulator': SIMULATOR_AVAILABLE,
            'powerpoint_generator': PPT_AVAILABLE,
            'report_generator': REPORT_AVAILABLE
        },
        'endpoints': {
            'GET /': 'This help page',
            'GET /health': 'Health check',
            'POST /api/simulate': 'Run network simulation',
            'POST /api/generate-proposal': 'Generate PowerPoint proposal',
            'POST /api/generate-report': 'Generate PDF report'
        }
    })

@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'features': {
            'simulator': SIMULATOR_AVAILABLE,
            'powerpoint': PPT_AVAILABLE,
            'report': REPORT_AVAILABLE
        }
    }), 200

@app.route('/api/simulate', methods=['POST'])
def simulate_network():
    """Run network simulation"""
    if not SIMULATOR_AVAILABLE:
        return jsonify({
            'status': 'error',
            'message': 'Network simulator not available. Install: pip install networkx pandas'
        }), 501
    
    try:
        data = request.json
        topology = data.get('topology', {})
        scenario = data.get('scenario', 'sd-wan')
        
        simulator = NetworkSimulator()
        results = simulator.run_simulation(topology, scenario)
        
        return jsonify({
            'status': 'success',
            'simulation_id': results['simulation_id'],
            'scenario': scenario,
            'metrics': results['metrics'],
            'recommendations': results['recommendations'],
            'cost_analysis': results['cost_analysis']
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/generate-proposal', methods=['POST'])
def generate_proposal():
    """Generate PowerPoint proposal"""
    if not PPT_AVAILABLE:
        return jsonify({
            'status': 'error',
            'message': 'PowerPoint generator not available. Install: pip install python-pptx'
        }), 501
    
    try:
        data = request.json
        topology = data.get('topology', {})
        simulation_results = data.get('simulation_results', {})
        
        ppt_gen = PowerPointGenerator()
        output_file = ppt_gen.create_proposal(topology, simulation_results)
        
        return send_file(
            output_file,
            as_attachment=True,
            download_name=f'proposal_{datetime.now().strftime("%Y%m%d")}.pptx',
            mimetype='application/vnd.openxmlformats-officedocument.presentationml.presentation'
        )
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/generate-report', methods=['POST'])
def generate_report():
    """Generate PDF report"""
    if not REPORT_AVAILABLE:
        return jsonify({
            'status': 'error',
            'message': 'Report generator not available. Install: pip install reportlab'
        }), 501
    
    try:
        data = request.json
        simulation_id = data.get('simulation_id')
        
        report_gen = ReportGenerator()
        output_file = report_gen.create_report(simulation_id)
        
        return send_file(
            output_file,
            as_attachment=True,
            download_name=f'report_{simulation_id}.pdf',
            mimetype='application/pdf'
        )
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/test', methods=['GET'])
def test():
    """Test endpoint"""
    return jsonify({
        'status': 'working',
        'message': 'API is functioning correctly',
        'timestamp': datetime.now().isoformat()
    })

# ==================== MAIN ====================

if __name__ == '__main__':
    print("=" * 60)
    print("Enterprise Network Solutioning Simulator")
    print("=" * 60)
    print(f"Platform: {platform.system()}")
    print(f"Python: {platform.python_version()}")
    print(f"Features loaded:")
    print(f"  - Network Simulator: {'✅' if SIMULATOR_AVAILABLE else '❌'}")
    print(f"  - PowerPoint Generator: {'✅' if PPT_AVAILABLE else '❌'}")
    print(f"  - Report Generator: {'✅' if REPORT_AVAILABLE else '❌'}")
    print("=" * 60)
    print("\n🌐 Starting server at http://localhost:5000")
    print("\n📡 Available endpoints:")
    print("  - GET  /                 - API Information")
    print("  - GET  /health           - Health Check")
    print("  - GET  /api/test         - Test Endpoint")
    print("  - POST /api/simulate     - Run Simulation")
    print("  - POST /api/generate-proposal - Generate PowerPoint")
    print("  - POST /api/generate-report   - Generate PDF")
    print("\n💡 Quick test:")
    print("  curl http://localhost:5000/health")
    print("\n📋 Or open in browser: http://localhost:5000")
    print("=" * 60)
    print("\n⚠️  Press Ctrl+C to stop the server\n")
    
    # Run the app
    app.run(host='0.0.0.0', port=5000, debug=True, threaded=True)