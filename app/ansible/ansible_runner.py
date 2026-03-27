# app/ansible/ansible_runner.py
import subprocess
import yaml
import os
import logging
from pathlib import Path
import sys
import platform

logger = logging.getLogger(__name__)

class AnsibleOrchestrator:
    def __init__(self):
        self.playbook_dir = Path(__file__).parent.parent.parent / "ansible" / "playbooks"
        self.inventory_dir = Path(__file__).parent.parent.parent / "ansible" / "inventory"
        self.is_windows = platform.system() == "Windows"
        
    def run_playbook(self, playbook_name, inventory_data):
        """Run Ansible playbook for network configuration"""
        try:
            # Save inventory to file
            inventory_file = self._create_inventory(inventory_data)
            
            # Run playbook using subprocess (Windows compatible)
            playbook_path = self.playbook_dir / f"{playbook_name}.yml"
            
            if not playbook_path.exists():
                raise FileNotFoundError(f"Playbook {playbook_name} not found at {playbook_path}")
            
            # Build ansible command
            cmd = [
                "ansible-playbook",
                str(playbook_path),
                "-i", str(inventory_file),
                "--connection", "local"
            ]
            
            # Run command
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                shell=self.is_windows
            )
            
            if result.returncode == 0:
                return {
                    'status': 'success',
                    'output': result.stdout,
                    'returncode': result.returncode
                }
            else:
                return {
                    'status': 'failed',
                    'error': result.stderr,
                    'output': result.stdout,
                    'returncode': result.returncode
                }
                
        except Exception as e:
            logger.error(f"Ansible execution error: {str(e)}")
            # Return mock data for testing when Ansible not available
            return {
                'status': 'simulated',
                'message': 'Ansible execution simulated (Windows compatibility mode)',
                'playbook': playbook_name,
                'mock_config': self._generate_mock_config(playbook_name, inventory_data)
            }
    
    def _create_inventory(self, inventory_data):
        """Create dynamic inventory file"""
        inventory_file = self.inventory_dir / "dynamic_inventory.yml"
        
        with open(inventory_file, 'w') as f:
            yaml.dump(inventory_data, f, default_flow_style=False)
        
        return str(inventory_file)
    
    def _generate_mock_config(self, playbook_name, inventory_data):
        """Generate mock configuration for testing"""
        if playbook_name == "sdwan_config":
            return self._generate_sdwan_mock(inventory_data)
        elif playbook_name == "5g_config":
            return self._generate_5g_mock(inventory_data)
        else:
            return {"status": "mock_config_generated"}
    
    def _generate_sdwan_mock(self, inventory_data):
        """Generate mock SD-WAN configuration"""
        config = {
            "device_configurations": [],
            "timestamp": __import__('datetime').datetime.now().isoformat()
        }
        
        if "sdwan_edges" in inventory_data:
            for host in inventory_data["sdwan_edges"].get("hosts", {}):
                host_config = {
                    "host": host,
                    "interface_config": {
                        "description": "SD-WAN Uplink",
                        "bandwidth": inventory_data["sdwan_edges"]["hosts"][host].get("bandwidth", 100),
                        "ip_address": inventory_data["sdwan_edges"]["hosts"][host].get("ip_address", "dhcp"),
                        "status": "configured"
                    },
                    "vrf_config": {
                        "name": "SDWAN",
                        "rd": "65000:1",
                        "route_target": "65000:1"
                    },
                    "policy_config": {
                        "name": "SDWAN-POLICY",
                        "application_aware_routing": "enabled"
                    }
                }
                config["device_configurations"].append(host_config)
        
        return config
    
    def _generate_5g_mock(self, inventory_data):
        """Generate mock 5G configuration"""
        config = {
            "network_slices": [],
            "timestamp": __import__('datetime').datetime.now().isoformat()
        }
        
        if "5g_core" in inventory_data:
            for host in inventory_data["5g_core"].get("hosts", {}):
                slice_config = {
                    "host": host,
                    "slice_id": inventory_data["5g_core"]["hosts"][host].get("slice_id", "slice-001"),
                    "bandwidth": inventory_data["5g_core"]["hosts"][host].get("bandwidth", 100),
                    "latency": inventory_data["5g_core"]["hosts"][host].get("latency", 10),
                    "priority": inventory_data["5g_core"]["hosts"][host].get("priority", 1),
                    "status": "configured"
                }
                config["network_slices"].append(slice_config)
        
        return config
    
    def generate_sd_wan_config(self, site_data):
        """Generate SD-WAN configuration"""
        config = f"""
# SD-WAN Configuration for {site_data.get('site_name', 'site')}
# Generated by Enterprise Network Solutioning Simulator

! Configure interface
interface {site_data.get('interface', 'GigabitEthernet1')}
 description SD-WAN Uplink to Cloud
 bandwidth {site_data.get('bandwidth', 100)}
 ip address {site_data.get('ip_address', 'dhcp')}
 no shutdown

! Configure VRF
vrf definition SDWAN
 rd {site_data.get('rd', '65000:1')}
 route-target export {site_data.get('rt', '65000:1')}
 route-target import {site_data.get('rt', '65000:1')}

! Configure Application-Aware Routing
policy-map type control SDWAN-POLICY
 class type control critical
  set path preference direct-internet
 class type control standard
  set path preference mpls

! End of configuration
"""
        return config
    
    def generate_5g_config(self, site_data):
        """Generate 5G configuration"""
        config = f"""
# 5G Network Configuration for {site_data.get('site_name', 'site')}
# Generated by Enterprise Network Solutioning Simulator

# Network Slice Configuration
slice_id: {site_data.get('slice_id', 'enterprise-slice-001')}
slice_name: {site_data.get('slice_name', 'Enterprise Slice')}
bandwidth: {site_data.get('bandwidth', 100)} Mbps
latency: {site_data.get('latency', 10)} ms
priority: {site_data.get('priority', 1)}

# QoS Policies
qos_profile:
  guaranteed_throughput: {site_data.get('throughput', 50)} Mbps
  max_latency: {site_data.get('max_latency', 20)} ms
  packet_loss: {site_data.get('packet_loss', 0.1)}%

# UPF Configuration
upf:
  n3_address: {site_data.get('n3_address', '192.168.1.1')}
  n4_address: {site_data.get('n4_address', '192.168.2.1')}
  n6_address: {site_data.get('n6_address', '192.168.3.1')}

# End of configuration
"""
        return config