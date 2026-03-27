# app/routes.py
from flask import Blueprint, request, jsonify, send_file
from app.simulator.network_simulator import NetworkSimulator
from app.generators.pptx_generator import PowerPointGenerator
from app.generators.report_generator import ReportGenerator
import logging
import os
import json
import platform

# Windows compatibility - handle missing modules
try:
    from app.ansible.ansible_runner import AnsibleOrchestrator
except ImportError:
    print("⚠️  Ansible orchestrator not available (Windows compatibility mode)")
    AnsibleOrchestrator = None

try:
    from app.aws.deployment_manager import AWSDeploymentManager
except ImportError:
    print("⚠️  AWS deployment not available (boto3 may not be installed)")
    AWSDeploymentManager = None

api_bp = Blueprint('api', __name__)
logger = logging.getLogger(__name__)

@api_bp.route('/simulate', methods=['POST'])
def simulate_network():
    """Run network simulation based on topology input"""
    try:
        data = request.json
        topology = data.get('topology', {})
        scenario = data.get('scenario', 'sd-wan')
        
        simulator = NetworkSimulator()
        results = simulator.run_simulation(topology, scenario)
        
        return jsonify({
            'status': 'success',
            'simulation_id': results['simulation_id'],
            'metrics': results['metrics'],
            'recommendations': results['recommendations'],
            'cost_analysis': results['cost_analysis']
        }), 200
    except Exception as e:
        logger.error(f"Simulation error: {str(e)}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@api_bp.route('/generate-proposal', methods=['POST'])
def generate_proposal():
    """Generate client-facing PowerPoint proposal"""
    try:
        data = request.json
        topology = data.get('topology', {})
        simulation_results = data.get('simulation_results', {})
        
        ppt_generator = PowerPointGenerator()
        proposal_file = ppt_generator.create_proposal(topology, simulation_results)
        
        return send_file(
            proposal_file,
            as_attachment=True,
            download_name='network_solution_proposal.pptx',
            mimetype='application/vnd.openxmlformats-officedocument.presentationml.presentation'
        )
    except Exception as e:
        logger.error(f"Proposal generation error: {str(e)}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@api_bp.route('/generate-report', methods=['POST'])
def generate_report():
    """Generate configuration and cost-benefit analysis report"""
    try:
        data = request.json
        simulation_id = data.get('simulation_id')
        
        report_generator = ReportGenerator()
        report_file = report_generator.create_report(simulation_id)
        
        return send_file(
            report_file,
            as_attachment=True,
            download_name=f'report_{simulation_id}.pdf',
            mimetype='application/pdf'
        )
    except Exception as e:
        logger.error(f"Report generation error: {str(e)}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@api_bp.route('/deploy-aws', methods=['POST'])
def deploy_to_aws():
    """Deploy simulation backend to AWS"""
    if AWSDeploymentManager is None:
        return jsonify({
            'status': 'error',
            'message': 'AWS deployment not available. Install boto3: pip install boto3'
        }), 501
    
    try:
        data = request.json
        config = data.get('aws_config', {})
        
        aws_manager = AWSDeploymentManager(config)
        deployment_result = aws_manager.deploy()
        
        return jsonify({
            'status': 'success',
            'deployment_details': deployment_result
        }), 200
    except Exception as e:
        logger.error(f"AWS deployment error: {str(e)}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@api_bp.route('/run-ansible', methods=['POST'])
def run_ansible_playbook():
    """Execute Ansible playbook for network configuration"""
    if AnsibleOrchestrator is None:
        # Return mock data for Windows compatibility
        return jsonify({
            'status': 'simulated',
            'message': 'Ansible execution simulated (Windows compatibility mode)',
            'mock_config': {
                'playbook': request.json.get('playbook'),
                'status': 'mock_generated',
                'note': 'Install ansible-runner on Linux/Mac for full functionality'
            }
        }), 200
    
    try:
        data = request.json
        playbook_name = data.get('playbook')
        inventory = data.get('inventory', {})
        
        orchestrator = AnsibleOrchestrator()
        result = orchestrator.run_playbook(playbook_name, inventory)
        
        return jsonify({
            'status': 'success',
            'playbook_output': result
        }), 200
    except Exception as e:
        logger.error(f"Ansible execution error: {str(e)}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@api_bp.route('/system-info', methods=['GET'])
def system_info():
    """Get system information (Windows compatibility info)"""
    return jsonify({
        'platform': platform.system(),
        'platform_version': platform.version(),
        'python_version': platform.python_version(),
        'ansible_available': AnsibleOrchestrator is not None,
        'aws_available': AWSDeploymentManager is not None,
        'windows_compatibility_mode': platform.system() == "Windows"
    })