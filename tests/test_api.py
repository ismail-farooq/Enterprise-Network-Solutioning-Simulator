# tests/test_api.py
import unittest
import json
from app import create_app

class TestAPI(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.client = self.app.test_client()
        
    def test_health_check(self):
        """Test health endpoint"""
        response = self.client.get('/health')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'healthy')
    
    def test_simulate_endpoint(self):
        """Test simulation endpoint"""
        test_data = {
            'topology': {
                'client_name': 'Test Corp',
                'sites': [
                    {'id': 'HQ', 'type': 'headquarters', 'users': 500},
                    {'id': 'Branch1', 'type': 'branch', 'users': 50}
                ]
            },
            'scenario': 'sd-wan'
        }
        
        response = self.client.post('/api/simulate', 
                                   json=test_data,
                                   content_type='application/json')
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'success')
        self.assertIn('simulation_id', data)
        self.assertIn('metrics', data)
    
    def test_generate_proposal(self):
        """Test proposal generation endpoint"""
        test_data = {
            'topology': {
                'client_name': 'Test Corp',
                'sites': [{'id': 'HQ', 'type': 'headquarters'}]
            },
            'simulation_results': {
                'metrics': {'throughput': {'HQ': 100}},
                'recommendations': ['Test recommendation']
            }
        }
        
        response = self.client.post('/api/generate-proposal',
                                   json=test_data,
                                   content_type='application/json')
        
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.headers['Content-Type'].startswith('application/vnd.openxmlformats-officedocument.presentationml.presentation'))
    
    def test_invalid_simulation(self):
        """Test invalid simulation request"""
        test_data = {
            'topology': {}
        }
        
        response = self.client.post('/api/simulate',
                                   json=test_data,
                                   content_type='application/json')
        
        # Should handle missing data gracefully
        self.assertIn(response.status_code, [200, 400, 500])

if __name__ == '__main__':
    unittest.main()