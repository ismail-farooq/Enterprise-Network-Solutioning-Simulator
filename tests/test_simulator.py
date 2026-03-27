# tests/test_simulator.py
import unittest
import json
from app.simulator.network_simulator import NetworkSimulator

class TestNetworkSimulator(unittest.TestCase):
    def setUp(self):
        self.simulator = NetworkSimulator()
        self.test_topology = {
            'client_name': 'Test Enterprise',
            'sites': [
                {'id': 'HQ', 'type': 'headquarters', 'users': 500, 'location': 'New York'},
                {'id': 'DC1', 'type': 'datacenter', 'users': 200, 'location': 'Chicago'},
                {'id': 'Branch1', 'type': 'branch', 'users': 50, 'location': 'Boston'},
                {'id': 'Branch2', 'type': 'branch', 'users': 75, 'location': 'Philadelphia'}
            ],
            'connections': [
                {'source': 'HQ', 'target': 'DC1', 'bandwidth': 1000, 'latency': 5, 'type': 'mpls'},
                {'source': 'HQ', 'target': 'Branch1', 'bandwidth': 100, 'latency': 10, 'type': 'internet'},
                {'source': 'HQ', 'target': 'Branch2', 'bandwidth': 100, 'latency': 12, 'type': 'internet'}
            ]
        }
    
    def test_sdwan_simulation(self):
        """Test SD-WAN simulation"""
        results = self.simulator.run_simulation(self.test_topology, 'sd-wan')
        
        self.assertIn('simulation_id', results)
        self.assertIn('metrics', results)
        self.assertIn('recommendations', results)
        self.assertIn('cost_analysis', results)
        
        metrics = results['metrics']
        self.assertIn('throughput', metrics)
        self.assertIn('latency', metrics)
        self.assertIn('packet_loss', metrics)
        
        # Check that metrics exist for all sites
        self.assertEqual(len(metrics['throughput']), len(self.test_topology['sites']))
    
    def test_5g_simulation(self):
        """Test 5G simulation"""
        results = self.simulator.run_simulation(self.test_topology, '5g')
        
        metrics = results['metrics']
        self.assertIn('throughput', metrics)
        self.assertIn('latency', metrics)
        self.assertIn('reliability', metrics)
        self.assertIn('coverage', metrics)
        
        # 5G should have lower latency than SD-WAN
        sdwan_results = self.simulator.run_simulation(self.test_topology, 'sd-wan')
        avg_5g_latency = sum(metrics['latency'].values()) / len(metrics['latency'])
        avg_sdwan_latency = sum(sdwan_results['metrics']['latency'].values()) / len(sdwan_results['metrics']['latency'])
        
        self.assertLess(avg_5g_latency, avg_sdwan_latency)
    
    def test_hybrid_simulation(self):
        """Test hybrid SD-WAN + 5G simulation"""
        results = self.simulator.run_simulation(self.test_topology, 'hybrid')
        
        metrics = results['metrics']
        self.assertIn('sd_wan', metrics)
        self.assertIn('5g', metrics)
        self.assertIn('hybrid_optimization', metrics)
        
        hybrid_opt = metrics['hybrid_optimization']
        self.assertIn('load_balancing_efficiency', hybrid_opt)
        self.assertIn('failover_time_ms', hybrid_opt)
        self.assertIn('cost_savings_percent', hybrid_opt)
    
    def test_cost_analysis(self):
        """Test cost-benefit analysis"""
        results = self.simulator.run_simulation(self.test_topology, 'sd-wan')
        cost_analysis = results['cost_analysis']
        
        self.assertIn('capex', cost_analysis)
        self.assertIn('opex_monthly', cost_analysis)
        self.assertIn('savings_monthly', cost_analysis)
        self.assertIn('roi_years', cost_analysis)
        
        # Verify cost calculations
        self.assertGreater(cost_analysis['capex']['total'], 0)
        self.assertGreater(cost_analysis['opex_monthly']['total'], 0)
        
    def test_recommendations(self):
        """Test recommendation generation"""
        results = self.simulator.run_simulation(self.test_topology, 'sd-wan')
        recommendations = results['recommendations']
        
        self.assertIsInstance(recommendations, list)
        self.assertGreater(len(recommendations), 0)
        
        # Check for specific recommendation content
        recommendation_text = ' '.join(recommendations).lower()
        self.assertIn('dynamic path selection', recommendation_text)

class TestReportGeneration(unittest.TestCase):
    def setUp(self):
        self.simulator = NetworkSimulator()
        self.test_topology = {
            'client_name': 'Test Enterprise',
            'sites': [
                {'id': 'HQ', 'type': 'headquarters', 'users': 500},
                {'id': 'Branch1', 'type': 'branch', 'users': 50}
            ]
        }
    
    def test_report_creation(self):
        """Test report generation"""
        from app.generators.report_generator import ReportGenerator
        
        simulation_results = self.simulator.run_simulation(self.test_topology, 'sd-wan')
        report_gen = ReportGenerator()
        
        # This would create a PDF in production
        # For testing, we'll just check the method exists
        self.assertTrue(hasattr(report_gen, 'create_report'))

if __name__ == '__main__':
    unittest.main()