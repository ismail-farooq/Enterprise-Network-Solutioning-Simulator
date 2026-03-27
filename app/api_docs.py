# app/api_docs.py
"""
API Documentation for the Network Simulator
"""
from flask import Blueprint, render_template_string

docs_bp = Blueprint('docs', __name__)

DOCS_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Network Simulator API Documentation</title>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background: #f5f5f5;
        }
        h1 {
            color: #333;
            border-bottom: 3px solid #007bff;
            padding-bottom: 10px;
        }
        .endpoint {
            background: white;
            border-radius: 8px;
            padding: 20px;
            margin: 20px 0;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        .method {
            display: inline-block;
            padding: 5px 10px;
            border-radius: 4px;
            font-weight: bold;
            margin-right: 10px;
        }
        .post { background: #28a745; color: white; }
        .get { background: #007bff; color: white; }
        .url {
            font-family: monospace;
            font-size: 18px;
        }
        pre {
            background: #f4f4f4;
            padding: 15px;
            border-radius: 5px;
            overflow-x: auto;
        }
        .example {
            margin-top: 15px;
        }
        .badge {
            display: inline-block;
            padding: 3px 8px;
            border-radius: 3px;
            font-size: 12px;
            margin-left: 10px;
        }
        .required { background: #dc3545; color: white; }
        .optional { background: #6c757d; color: white; }
    </style>
</head>
<body>
    <h1>🚀 Enterprise Network Solutioning Simulator API</h1>
    <p>Comprehensive API for network simulation, proposal generation, and infrastructure deployment.</p>
    
    <div class="endpoint">
        <span class="method get">GET</span>
        <span class="url">/health</span>
        <span class="badge optional">Public</span>
        <p>Health check endpoint to verify service availability.</p>
        <div class="example">
            <strong>Example Response:</strong>
            <pre>{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00Z"
}</pre>
        </div>
    </div>
    
    <div class="endpoint">
        <span class="method post">POST</span>
        <span class="url">/api/simulate</span>
        <span class="badge required">Auth Required</span>
        <p>Run network simulation based on topology and scenario.</p>
        
        <strong>Request Body:</strong>
        <pre>{
  "topology": {
    "client_name": "Enterprise Corp",
    "sites": [
      {
        "id": "HQ",
        "type": "headquarters",
        "users": 500,
        "location": "New York"
      },
      {
        "id": "Branch1",
        "type": "branch",
        "users": 50,
        "location": "Boston"
      }
    ],
    "connections": [
      {
        "source": "HQ",
        "target": "Branch1",
        "bandwidth": 100,
        "latency": 10,
        "type": "internet"
      }
    ]
  },
  "scenario": "sd-wan"
}</pre>
        
        <strong>Response:</strong>
        <pre>{
  "status": "success",
  "simulation_id": "abc12345",
  "metrics": {
    "throughput": {"HQ": 425.5, "Branch1": 42.5},
    "latency": {"HQ": 12.3, "Branch1": 18.7},
    "packet_loss": {"HQ": 0.05, "Branch1": 0.08}
  },
  "recommendations": [
    "Implement dynamic path selection",
    "Deploy edge compute at HQ"
  ],
  "cost_analysis": {
    "capex": {"total": 200000},
    "roi_years": 2.5
  }
}</pre>
    </div>
    
    <div class="endpoint">
        <span class="method post">POST</span>
        <span class="url">/api/generate-proposal</span>
        <span class="badge required">Auth Required</span>
        <p>Generate client-facing PowerPoint proposal from simulation results.</p>
        
        <strong>Request Body:</strong>
        <pre>{
  "topology": {
    "client_name": "Enterprise Corp",
    "sites": [...]
  },
  "simulation_results": {
    "metrics": {...},
    "recommendations": [...],
    "cost_analysis": {...}
  }
}</pre>
        
        <strong>Response:</strong> PowerPoint file (application/vnd.openxmlformats-officedocument.presentationml.presentation)
    </div>
    
    <div class="endpoint">
        <span class="method post">POST</span>
        <span class="url">/api/generate-report</span>
        <span class="badge required">Auth Required</span>
        <p>Generate detailed configuration and cost-benefit analysis report.</p>
        
        <strong>Request Body:</strong>
        <pre>{
  "simulation_id": "abc12345"
}</pre>
        
        <strong>Response:</strong> PDF report (application/pdf)
    </div>
    
    <div class="endpoint">
        <span class="method post">POST</span>
        <span class="url">/api/deploy-aws</span>
        <span class="badge required">Admin Only</span>
        <p>Deploy the simulation platform to AWS infrastructure.</p>
        
        <strong>Request Body:</strong>
        <pre>{
  "aws_config": {
    "key_name": "my-key-pair",
    "region": "us-east-1",
    "instance_type": "t3.micro",
    "environment": "production"
  }
}</pre>
        
        <strong>Response:</strong>
        <pre>{
  "status": "success",
  "deployment_details": {
    "vpc_id": "vpc-12345",
    "instances": ["i-12345", "i-67890"],
    "load_balancer": {
      "dns_name": "simulator-alb-12345.elb.amazonaws.com"
    }
  }
}</pre>
    </div>
    
    <div class="endpoint">
        <span class="method post">POST</span>
        <span class="url">/api/run-ansible</span>
        <span class="badge required">Auth Required</span>
        <p>Execute Ansible playbook for network device configuration.</p>
        
        <strong>Request Body:</strong>
        <pre>{
  "playbook": "sdwan_config",
  "inventory": {
    "sdwan_edges": {
      "hosts": {
        "branch1": {
          "ansible_host": "192.168.1.10",
          "interface": "GigabitEthernet1",
          "bandwidth": 100
        }
      }
    }
  }
}</pre>
        
        <strong>Response:</strong>
        <pre>{
  "status": "success",
  "playbook_output": "PLAY RECAP ..."
}</pre>
    </div>
    
    <div class="endpoint">
        <span class="method get">GET</span>
        <span class="url">/api/scenarios</span>
        <span class="badge optional">Public</span>
        <p>List available simulation scenarios.</p>
        
        <strong>Response:</strong>
        <pre>{
  "scenarios": [
    {
      "id": "sd-wan",
      "name": "SD-WAN Simulation",
      "description": "Simulate SD-WAN with dynamic path selection"
    },
    {
      "id": "5g",
      "name": "5G Network Simulation",
      "description": "Simulate 5G with network slicing"
    },
    {
      "id": "hybrid",
      "name": "Hybrid Network",
      "description": "Combine SD-WAN and 5G capabilities"
    }
  ]
}</pre>
    </div>
    
    <h2>📊 Simulation Scenarios</h2>
    <ul>
        <li><strong>sd-wan</strong> - SD-WAN network simulation with dynamic path selection, application-aware routing</li>
        <li><strong>5g</strong> - 5G network simulation with network slicing, ultra-low latency, high bandwidth</li>
        <li><strong>hybrid</strong> - Combined SD-WAN and 5G simulation with automatic failover and optimization</li>
    </ul>
    
    <h2>🔧 Error Codes</h2>
    <ul>
        <li><strong>200</strong> - Success</li>
        <li><strong>400</strong> - Bad Request (invalid parameters)</li>
        <li><strong>401</strong> - Unauthorized (authentication required)</li>
        <li><strong>404</strong> - Not Found</li>
        <li><strong>500</strong> - Internal Server Error</li>
    </ul>
    
    <h2>💻 CLI Usage</h2>
    <pre>
# Run simulation
python run.py simulate --topology topology.json --scenario sd-wan

# Generate proposal
python run.py generate-proposal --results simulation_results.json

# Deploy to AWS
python run.py deploy-aws --config aws_config.json

# Run Ansible playbook
python run.py run-ansible --playbook sdwan_config --inventory inventory.json
    </pre>
</body>
</html>
"""

@docs_bp.route('/docs')
def api_docs():
    """Serve API documentation"""
    return render_template_string(DOCS_HTML)