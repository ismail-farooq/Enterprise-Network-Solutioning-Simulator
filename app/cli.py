# app/cli.py
"""
Command-line interface for the network simulator
"""
import click
import json
import os
from app.simulator.network_simulator import NetworkSimulator
from app.generators.pptx_generator import PowerPointGenerator
from app.generators.report_generator import ReportGenerator
from app.ansible.ansible_runner import AnsibleOrchestrator
from app.aws.deployment_manager import AWSDeploymentManager

@click.group()
def cli():
    """Enterprise Network Solutioning Simulator CLI"""
    pass

@cli.command()
@click.option('--topology', '-t', required=True, help='Path to topology JSON file')
@click.option('--scenario', '-s', default='sd-wan', help='Simulation scenario (sd-wan/5g/hybrid)')
@click.option('--output', '-o', default='simulation_results.json', help='Output file for results')
def simulate(topology, scenario, output):
    """Run network simulation"""
    click.echo(f"Loading topology from {topology}...")
    
    with open(topology, 'r') as f:
        topology_data = json.load(f)
    
    simulator = NetworkSimulator()
    click.echo(f"Running {scenario.upper()} simulation...")
    
    results = simulator.run_simulation(topology_data, scenario)
    
    with open(output, 'w') as f:
        json.dump(results, f, indent=2)
    
    click.echo(f"✅ Simulation complete! Results saved to {output}")
    click.echo(f"📊 Simulation ID: {results['simulation_id']}")
    click.echo(f"💰 Estimated ROI: {results['cost_analysis']['roi_years']} years")

@cli.command()
@click.option('--results', '-r', required=True, help='Path to simulation results JSON file')
@click.option('--output', '-o', default='proposal.pptx', help='Output PowerPoint file')
def generate_proposal(results, output):
    """Generate client-facing PowerPoint proposal"""
    click.echo(f"Loading simulation results from {results}...")
    
    with open(results, 'r') as f:
        simulation_results = json.load(f)
    
    ppt_generator = PowerPointGenerator()
    click.echo("Generating proposal presentation...")
    
    output_file = ppt_generator.create_proposal(
        simulation_results['topology'],
        simulation_results
    )
    
    click.echo(f"✅ Proposal generated: {output_file}")

@cli.command()
@click.option('--simulation-id', '-i', required=True, help='Simulation ID')
@click.option('--output', '-o', default='report.pdf', help='Output PDF file')
def generate_report(simulation_id, output):
    """Generate configuration and cost-benefit report"""
    click.echo(f"Generating report for simulation ID: {simulation_id}...")
    
    report_generator = ReportGenerator()
    output_file = report_generator.create_report(simulation_id)
    
    click.echo(f"✅ Report generated: {output_file}")

@cli.command()
@click.option('--playbook', '-p', required=True, help='Ansible playbook name')
@click.option('--inventory', '-i', required=True, help='Inventory file path')
def run_ansible(playbook, inventory):
    """Execute Ansible playbook"""
    click.echo(f"Running Ansible playbook: {playbook}...")
    
    with open(inventory, 'r') as f:
        inventory_data = json.load(f)
    
    orchestrator = AnsibleOrchestrator()
    result = orchestrator.run_playbook(playbook, inventory_data)
    
    if result['status'] == 'success':
        click.echo(f"✅ Ansible playbook completed successfully!")
        click.echo(f"Output: {result['output']}")
    else:
        click.echo(f"❌ Ansible playbook failed!")
        click.echo(f"Error: {result['error']}")

@cli.command()
@click.option('--config', '-c', required=True, help='AWS configuration JSON file')
def deploy_aws(config):
    """Deploy to AWS infrastructure"""
    click.echo("Deploying to AWS...")
    
    with open(config, 'r') as f:
        config_data = json.load(f)
    
    deployer = AWSDeploymentManager(config_data)
    
    try:
        results = deployer.deploy()
        click.echo(f"✅ AWS Deployment successful!")
        click.echo(f"📡 Load Balancer URL: http://{results['load_balancer']['dns_name']}")
        click.echo(f"🖥️  EC2 Instances: {', '.join(results['instances'])}")
    except Exception as e:
        click.echo(f"❌ Deployment failed: {str(e)}")

@cli.command()
def list_scenarios():
    """List available simulation scenarios"""
    scenarios = [
        ('sd-wan', 'SD-WAN network simulation with dynamic path selection'),
        ('5g', '5G network simulation with network slicing'),
        ('hybrid', 'Hybrid SD-WAN + 5G simulation')
    ]
    
    click.echo("\n📋 Available Simulation Scenarios:\n")
    for scenario, description in scenarios:
        click.echo(f"  • {scenario.upper()}: {description}")
    click.echo("")

if __name__ == '__main__':
    cli()