# app/generators/report_generator.py
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
import os
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class ReportGenerator:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        
    def create_report(self, simulation_id):
        """Generate comprehensive configuration and cost-benefit report"""
        # In production, retrieve simulation results from database
        # For now, create sample data
        simulation_results = self._get_simulation_results(simulation_id)
        
        output_file = f"reports/config_report_{simulation_id}_{datetime.now().strftime('%Y%m%d')}.pdf"
        doc = SimpleDocTemplate(output_file, pagesize=letter)
        
        story = []
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30
        )
        title = Paragraph("Enterprise Network Configuration Report", title_style)
        story.append(title)
        story.append(Spacer(1, 12))
        
        # Simulation info
        info_text = f"""
        <b>Simulation ID:</b> {simulation_id}<br/>
        <b>Date:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}<br/>
        <b>Scenario:</b> {simulation_results['scenario']}<br/>
        <b>Sites Analyzed:</b> {len(simulation_results['topology'].get('sites', []))}<br/>
        """
        info_paragraph = Paragraph(info_text, self.styles['Normal'])
        story.append(info_paragraph)
        story.append(Spacer(1, 20))
        
        # Configuration Summary
        story.append(Paragraph("Configuration Summary", self.styles['Heading2']))
        story.append(Spacer(1, 12))
        
        config_data = self._generate_config_summary(simulation_results)
        config_table = Table(config_data)
        config_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(config_table)
        story.append(Spacer(1, 20))
        
        # Performance Metrics
        story.append(Paragraph("Performance Metrics", self.styles['Heading2']))
        story.append(Spacer(1, 12))
        
        metrics_data = self._generate_metrics_table(simulation_results['metrics'])
        metrics_table = Table(metrics_data)
        metrics_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(metrics_table)
        story.append(Spacer(1, 20))
        
        # Cost-Benefit Analysis
        story.append(Paragraph("Cost-Benefit Analysis", self.styles['Heading2']))
        story.append(Spacer(1, 12))
        
        cost_data = self._generate_cost_table(simulation_results['cost_analysis'])
        cost_table = Table(cost_data)
        cost_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(cost_table)
        story.append(Spacer(1, 20))
        
        # Recommendations
        story.append(Paragraph("Recommendations", self.styles['Heading2']))
        story.append(Spacer(1, 12))
        
        for rec in simulation_results['recommendations']:
            rec_text = f"• {rec}"
            rec_para = Paragraph(rec_text, self.styles['Normal'])
            story.append(rec_para)
            story.append(Spacer(1, 6))
        
        # Build PDF
        doc.build(story)
        
        return output_file
    
    def _get_simulation_results(self, simulation_id):
        """Retrieve simulation results (mock data for now)"""
        # In production, this would query a database
        return {
            'simulation_id': simulation_id,
            'scenario': 'hybrid',
            'topology': {
                'sites': [
                    {'id': 'HQ', 'type': 'headquarters', 'users': 500},
                    {'id': 'DC1', 'type': 'datacenter', 'users': 200},
                    {'id': 'Branch1', 'type': 'branch', 'users': 50}
                ]
            },
            'metrics': {
                'sd_wan': {
                    'throughput': {'HQ': 450, 'DC1': 800, 'Branch1': 85},
                    'latency': {'HQ': 12, 'DC1': 8, 'Branch1': 18},
                    'packet_loss': {'HQ': 0.05, 'DC1': 0.02, 'Branch1': 0.08}
                },
                '5g': {
                    'throughput': {'HQ': 350, 'DC1': 600, 'Branch1': 150},
                    'latency': {'HQ': 5, 'DC1': 4, 'Branch1': 7}
                },
                'hybrid_optimization': {
                    'load_balancing_efficiency': 87.5,
                    'failover_time_ms': 150,
                    'cost_savings_percent': 32.5
                }
            },
            'cost_analysis': {
                'capex': {'hardware': 150000, 'licensing': 50000, 'total': 200000},
                'opex_monthly': {'bandwidth': 5000, 'support': 10000, 'total': 15000},
                'savings_monthly': {'bandwidth_savings': 1500, 'operational_efficiency': 2500, 'total': 4000},
                'roi_years': 2.5,
                'payback_period_months': 30
            },
            'recommendations': [
                "Implement SD-WAN with 5G failover",
                "Deploy edge compute at HQ location",
                "Enable application-aware routing",
                "Implement zero-trust security"
            ]
        }
    
    def _generate_config_summary(self, results):
        """Generate configuration summary table"""
        data = [['Component', 'Configuration', 'Value']]
        
        topology = results['topology']
        data.append(['Number of Sites', 'All sites', str(len(topology.get('sites', [])))])
        
        # Add more configuration items based on simulation
        data.append(['SD-WAN Controller', 'Cloud-delivered', 'Enabled'])
        data.append(['5G Integration', 'Private 5G + Failover', 'Enabled'])
        data.append(['Security', 'Zero-trust', 'Enabled'])
        data.append(['Monitoring', 'Real-time analytics', 'Enabled'])
        
        return data
    
    def _generate_metrics_table(self, metrics):
        """Generate performance metrics table"""
        data = [['Metric', 'SD-WAN', '5G', 'Hybrid']]
        
        if 'sd_wan' in metrics and '5g' in metrics:
            sdwan_throughput = sum(metrics['sd_wan']['throughput'].values()) / len(metrics['sd_wan']['throughput'])
            _5g_throughput = sum(metrics['5g']['throughput'].values()) / len(metrics['5g']['throughput'])
            
            data.append([
                'Avg Throughput (Mbps)',
                f"{sdwan_throughput:.0f}",
                f"{_5g_throughput:.0f}",
                f"{(sdwan_throughput + _5g_throughput) / 2:.0f}"
            ])
            
            sdwan_latency = sum(metrics['sd_wan']['latency'].values()) / len(metrics['sd_wan']['latency'])
            _5g_latency = sum(metrics['5g']['latency'].values()) / len(metrics['5g']['latency'])
            
            data.append([
                'Avg Latency (ms)',
                f"{sdwan_latency:.1f}",
                f"{_5g_latency:.1f}",
                f"{(sdwan_latency + _5g_latency) / 2:.1f}"
            ])
        
        if 'hybrid_optimization' in metrics:
            hybrid = metrics['hybrid_optimization']
            data.append([
                'Load Balancing Efficiency',
                'N/A',
                'N/A',
                f"{hybrid.get('load_balancing_efficiency', 0)}%"
            ])
            data.append([
                'Failover Time (ms)',
                'N/A',
                'N/A',
                f"{hybrid.get('failover_time_ms', 0)}"
            ])
        
        return data
    
    def _generate_cost_table(self, cost_analysis):
        """Generate cost-benefit analysis table"""
        data = [['Category', 'Amount (USD)']]
        
        data.append(['CAPEX - Hardware', f"${cost_analysis['capex']['hardware']:,.0f}"])
        data.append(['CAPEX - Licensing', f"${cost_analysis['capex']['licensing']:,.0f}"])
        data.append(['Total CAPEX', f"${cost_analysis['capex']['total']:,.0f}"])
        data.append([''])
        data.append(['Monthly OPEX', f"${cost_analysis['opex_monthly']['total']:,.0f}"])
        data.append([''])
        data.append(['Monthly Savings', f"${cost_analysis['savings_monthly']['total']:,.0f}"])
        data.append([''])
        data.append(['ROI Period', f"{cost_analysis['roi_years']} years"])
        data.append(['Payback Period', f"{cost_analysis['payback_period_months']} months"])
        
        return data