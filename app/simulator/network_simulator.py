# app/simulator/network_simulator.py
import networkx as nx
import numpy as np
import pandas as pd
from datetime import datetime
import uuid
import logging

logger = logging.getLogger(__name__)

class NetworkSimulator:
    def __init__(self):
        self.simulation_results = {}
        
    def run_simulation(self, topology, scenario):
        """Run network simulation based on topology and scenario"""
        simulation_id = str(uuid.uuid4())[:8]
        
        # Create network graph
        G = self._create_network_graph(topology)
        
        # Run scenario-specific simulation
        if scenario == 'sd-wan':
            metrics = self._simulate_sd_wan(G, topology)
        elif scenario == '5g':
            metrics = self._simulate_5g_network(G, topology)
        else:
            metrics = self._simulate_hybrid_network(G, topology)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(metrics, scenario)
        
        results = {
            'simulation_id': simulation_id,
            'timestamp': datetime.now().isoformat(),
            'scenario': scenario,
            'topology': topology,
            'metrics': metrics,
            'recommendations': recommendations,
            'cost_analysis': self._calculate_costs(topology, metrics)
        }
        
        self.simulation_results[simulation_id] = results
        return results
    
    def _create_network_graph(self, topology):
        """Create network graph from topology data"""
        G = nx.Graph()
        
        # Add nodes (sites, data centers, etc.)
        sites = topology.get('sites', [])
        for site in sites:
            G.add_node(site['id'], 
                      type=site.get('type', 'branch'),
                      location=site.get('location'),
                      devices=site.get('devices', []))
        
        # Add edges (connections)
        connections = topology.get('connections', [])
        for conn in connections:
            G.add_edge(conn['source'], conn['target'],
                      bandwidth=conn.get('bandwidth', 100),
                      latency=conn.get('latency', 10),
                      type=conn.get('type', 'mpls'))
        
        return G
    
    def _simulate_sd_wan(self, G, topology):
        """Simulate SD-WAN network performance"""
        metrics = {
            'throughput': {},
            'latency': {},
            'jitter': {},
            'packet_loss': {},
            'application_performance': {}
        }
        
        sites = topology.get('sites', [])
        for site in sites:
            # Simulate network metrics based on site characteristics
            num_users = site.get('users', 100)
            bandwidth = site.get('bandwidth', 100)
            
            # Calculate throughput (Mbps)
            throughput = min(bandwidth * 0.85, num_users * 0.5)
            metrics['throughput'][site['id']] = round(throughput, 2)
            
            # Simulate latency (ms)
            latency = 10 + np.random.normal(0, 2)
            metrics['latency'][site['id']] = round(max(5, latency), 2)
            
            # Simulate jitter (ms)
            jitter = np.random.exponential(2)
            metrics['jitter'][site['id']] = round(jitter, 2)
            
            # Simulate packet loss (%)
            packet_loss = max(0, np.random.normal(0.1, 0.05))
            metrics['packet_loss'][site['id']] = round(packet_loss, 3)
        
        # Simulate application performance
        apps = ['VoIP', 'Video', 'ERP', 'Email', 'Web']
        for app in apps:
            metrics['application_performance'][app] = {
                'score': round(np.random.uniform(70, 99), 1),
                'latency_impact': round(np.random.uniform(5, 30), 1)
            }
        
        return metrics
    
    def _simulate_5g_network(self, G, topology):
        """Simulate 5G network performance"""
        metrics = {
            'throughput': {},
            'latency': {},
            'reliability': {},
            'coverage': {},
            'device_density': {}
        }
        
        sites = topology.get('sites', [])
        for site in sites:
            # 5G specific metrics
            metrics['throughput'][site['id']] = round(np.random.uniform(100, 1000), 2)
            metrics['latency'][site['id']] = round(np.random.uniform(1, 10), 2)
            metrics['reliability'][site['id']] = round(np.random.uniform(99.9, 99.999), 3)
            metrics['coverage'][site['id']] = round(np.random.uniform(85, 98), 1)
            metrics['device_density'][site['id']] = int(np.random.uniform(1000, 10000))
        
        return metrics
    
    def _simulate_hybrid_network(self, G, topology):
        """Simulate hybrid SD-WAN + 5G network"""
        sdwan_metrics = self._simulate_sd_wan(G, topology)
        _5g_metrics = self._simulate_5g_network(G, topology)
        
        return {
            'sd_wan': sdwan_metrics,
            '5g': _5g_metrics,
            'hybrid_optimization': {
                'load_balancing_efficiency': round(np.random.uniform(75, 95), 1),
                'failover_time_ms': int(np.random.uniform(50, 500)),
                'cost_savings_percent': round(np.random.uniform(20, 40), 1)
            }
        }
    
    def _calculate_costs(self, topology, metrics):
        """Calculate cost-benefit analysis"""
        sites = topology.get('sites', 10)
        users = topology.get('users', 1000)
        
        # CAPEX calculations
        hardware_cost = sites * 15000  # $15k per site
        licensing_cost = users * 50  # $50 per user
        
        # OPEX calculations
        monthly_bandwidth_cost = sites * 500  # $500 per site per month
        support_cost = users * 10  # $10 per user per month
        
        # Savings from SD-WAN optimization
        bandwidth_savings = monthly_bandwidth_cost * 0.3  # 30% savings
        operational_efficiency = support_cost * 0.25  # 25% efficiency gain
        
        total_capex = hardware_cost + licensing_cost
        total_opex = monthly_bandwidth_cost + support_cost
        total_savings = bandwidth_savings + operational_efficiency
        
        roi_years = total_capex / (total_savings * 12) if total_savings > 0 else 0
        
        return {
            'capex': {
                'hardware': hardware_cost,
                'licensing': licensing_cost,
                'total': total_capex
            },
            'opex_monthly': {
                'bandwidth': monthly_bandwidth_cost,
                'support': support_cost,
                'total': total_opex
            },
            'savings_monthly': {
                'bandwidth_savings': bandwidth_savings,
                'operational_efficiency': operational_efficiency,
                'total': total_savings
            },
            'roi_years': round(roi_years, 1),
            'payback_period_months': int(roi_years * 12) if roi_years > 0 else 0
        }
    
    def _generate_recommendations(self, metrics, scenario):
        """Generate recommendations based on simulation results"""
        recommendations = []
        
        if scenario == 'sd-wan':
            recommendations = [
                "Implement dynamic path selection based on application requirements",
                "Deploy edge compute at high-traffic branch locations",
                "Enable application-aware routing for critical business applications",
                "Implement ZTP (Zero Touch Provisioning) for rapid site deployment"
            ]
        elif scenario == '5g':
            recommendations = [
                "Deploy private 5G network for campus environments",
                "Implement network slicing for mission-critical applications",
                "Enable edge computing for ultra-low latency requirements",
                "Deploy redundant 5G connections for high availability"
            ]
        else:
            recommendations = [
                "Implement hybrid SD-WAN with 5G failover for business continuity",
                "Deploy unified orchestration platform for policy management",
                "Enable real-time analytics for network optimization",
                "Implement zero-trust security architecture across all connections"
            ]
        
        # Add specific recommendations based on metrics
        if scenario == 'sd-wan' and 'latency' in metrics:
            high_latency_sites = [site for site, lat in metrics['latency'].items() if lat > 20]
            if high_latency_sites:
                recommendations.append(f"Optimize latency for sites: {', '.join(high_latency_sites)} by implementing local breakout")
        
        return recommendations