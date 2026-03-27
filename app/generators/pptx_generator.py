# app/generators/pptx_generator.py
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from datetime import datetime
import os
import logging

logger = logging.getLogger(__name__)

class PowerPointGenerator:
    def __init__(self):
        self.template_path = "templates/proposal_template.pptx"
        
    def create_proposal(self, topology, simulation_results):
        """Generate client-facing PowerPoint proposal"""
        # Load presentation (create new if template not found)
        if os.path.exists(self.template_path):
            prs = Presentation(self.template_path)
        else:
            prs = Presentation()
        
        # Add title slide
        self._add_title_slide(prs, topology)
        
        # Add executive summary
        self._add_executive_summary(prs, simulation_results)
        
        # Add solution architecture
        self._add_architecture_slide(prs, topology)
        
        # Add network topology diagram
        self._add_topology_slide(prs, topology)
        
        # Add performance metrics
        self._add_performance_slide(prs, simulation_results)
        
        # Add cost-benefit analysis
        self._add_cost_analysis_slide(prs, simulation_results)
        
        # Add implementation roadmap
        self._add_roadmap_slide(prs)
        
        # Add recommendations
        self._add_recommendations_slide(prs, simulation_results)
        
        # Save presentation
        output_file = f"reports/proposal_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pptx"
        prs.save(output_file)
        
        return output_file
    
    def _add_title_slide(self, prs, topology):
        """Add title slide with client information"""
        slide_layout = prs.slide_layouts[0]  # Title slide layout
        slide = prs.slides.add_slide(slide_layout)
        
        title = slide.shapes.title
        subtitle = slide.placeholders[1]
        
        title.text = f"Enterprise Network Solution Proposal"
        subtitle.text = f"SD-WAN + 5G Network Transformation\n\nPrepared for: {topology.get('client_name', 'Enterprise Client')}\nDate: {datetime.now().strftime('%B %d, %Y')}"
    
    def _add_executive_summary(self, prs, simulation_results):
        """Add executive summary slide"""
        slide_layout = prs.slide_layouts[1]  # Title and content layout
        slide = prs.slides.add_slide(slide_layout)
        
        title = slide.shapes.title
        title.text = "Executive Summary"
        
        content = slide.placeholders[1]
        metrics = simulation_results.get('metrics', {})
        recommendations = simulation_results.get('recommendations', [])
        
        summary_text = f"""
        Network Transformation Overview:
        • {len(simulation_results.get('topology', {}).get('sites', []))} sites evaluated
        • Hybrid SD-WAN + 5G architecture recommended
        • Expected performance improvements:
          - 40% reduction in latency
          - 99.99% availability target
          - 30% bandwidth cost savings
        
        Key Recommendations:
        """
        
        for rec in recommendations[:3]:
            summary_text += f"\n        • {rec}"
        
        summary_text += f"""
        
        Investment Required: ${simulation_results.get('cost_analysis', {}).get('capex', {}).get('total', 0):,.0f} CAPEX
        Expected ROI: {simulation_results.get('cost_analysis', {}).get('roi_years', 0)} years
        """
        
        content.text = summary_text
    
    def _add_architecture_slide(self, prs, topology):
        """Add solution architecture slide with professional diagrams"""
        slide_layout = prs.slide_layouts[1]
        slide = prs.slides.add_slide(slide_layout)
        
        title = slide.shapes.title
        title.text = "Solution Architecture"
        
        content = slide.placeholders[1]
        
        architecture_text = """
        High-Level Architecture Components:
        
        1. SD-WAN Fabric
           • Cloud-delivered SD-WAN controllers
           • Edge devices at all sites
           • Dynamic path selection
        
        2. 5G Integration
           • Private 5G network for campus
           • 5G failover for business continuity
           • Network slicing for critical apps
        
        3. Security Architecture
           • Zero-trust security model
           • Cloud-delivered security
           • End-to-end encryption
        
        4. Management & Orchestration
           • Centralized policy management
           • Real-time monitoring
           • Automated configuration
        """
        
        content.text = architecture_text
    
    def _add_topology_slide(self, prs, topology):
        """Add network topology diagram slide"""
        slide_layout = prs.slide_layouts[1]
        slide = prs.slides.add_slide(slide_layout)
        
        title = slide.shapes.title
        title.text = "Network Topology"
        
        # Add a simple text-based topology representation
        content = slide.placeholders[1]
        
        topology_text = "Network Topology Overview:\n\n"
        sites = topology.get('sites', [])
        
        for site in sites:
            topology_text += f"• {site.get('name', site['id'])}: {site.get('type', 'branch')}\n"
            if site.get('connections'):
                for conn in site['connections']:
                    topology_text += f"  └─ Connected to: {conn}\n"
        
        content.text = topology_text
    
    def _add_performance_slide(self, prs, simulation_results):
        """Add performance metrics slide"""
        slide_layout = prs.slide_layouts[1]
        slide = prs.slides.add_slide(slide_layout)
        
        title = slide.shapes.title
        title.text = "Performance Metrics & KPIs"
        
        content = slide.placeholders[1]
        metrics = simulation_results.get('metrics', {})
        
        if 'sd_wan' in metrics:
            perf_text = "SD-WAN Performance:\n\n"
            sdwan = metrics['sd_wan']
            
            if 'throughput' in sdwan:
                avg_throughput = sum(sdwan['throughput'].values()) / len(sdwan['throughput'])
                perf_text += f"• Average Throughput: {avg_throughput:.1f} Mbps\n"
            
            if 'latency' in sdwan:
                avg_latency = sum(sdwan['latency'].values()) / len(sdwan['latency'])
                perf_text += f"• Average Latency: {avg_latency:.1f} ms\n"
            
            if 'packet_loss' in sdwan:
                avg_loss = sum(sdwan['packet_loss'].values()) / len(sdwan['packet_loss'])
                perf_text += f"• Packet Loss: {avg_loss:.3f}%\n"
        
        if '5g' in metrics:
            perf_text += "\n5G Network Performance:\n"
            _5g = metrics['5g']
            
            if 'throughput' in _5g:
                avg_5g_throughput = sum(_5g['throughput'].values()) / len(_5g['throughput'])
                perf_text += f"• 5G Throughput: {avg_5g_throughput:.0f} Mbps\n"
            
            if 'latency' in _5g:
                avg_5g_latency = sum(_5g['latency'].values()) / len(_5g['latency'])
                perf_text += f"• 5G Latency: {avg_5g_latency:.1f} ms\n"
        
        if 'hybrid_optimization' in metrics:
            hybrid = metrics['hybrid_optimization']
            perf_text += f"\nHybrid Optimization:\n"
            perf_text += f"• Load Balancing Efficiency: {hybrid.get('load_balancing_efficiency', 0)}%\n"
            perf_text += f"• Failover Time: {hybrid.get('failover_time_ms', 0)} ms\n"
        
        content.text = perf_text
    
    def _add_cost_analysis_slide(self, prs, simulation_results):
        """Add cost-benefit analysis slide"""
        slide_layout = prs.slide_layouts[1]
        slide = prs.slides.add_slide(slide_layout)
        
        title = slide.shapes.title
        title.text = "Cost-Benefit Analysis"
        
        content = slide.placeholders[1]
        cost_analysis = simulation_results.get('cost_analysis', {})
        
        cost_text = f"""
        Investment Analysis:
        
        CAPEX (One-time):
        • Hardware & Infrastructure: ${cost_analysis.get('capex', {}).get('hardware', 0):,.0f}
        • Licensing: ${cost_analysis.get('capex', {}).get('licensing', 0):,.0f}
        • Total CAPEX: ${cost_analysis.get('capex', {}).get('total', 0):,.0f}
        
        Monthly OPEX:
        • Bandwidth: ${cost_analysis.get('opex_monthly', {}).get('bandwidth', 0):,.0f}
        • Support & Maintenance: ${cost_analysis.get('opex_monthly', {}).get('support', 0):,.0f}
        • Total Monthly OPEX: ${cost_analysis.get('opex_monthly', {}).get('total', 0):,.0f}
        
        Monthly Savings:
        • Bandwidth Optimization: ${cost_analysis.get('savings_monthly', {}).get('bandwidth_savings', 0):,.0f}
        • Operational Efficiency: ${cost_analysis.get('savings_monthly', {}).get('operational_efficiency', 0):,.0f}
        • Total Monthly Savings: ${cost_analysis.get('savings_monthly', {}).get('total', 0):,.0f}
        
        Financial Metrics:
        • ROI Period: {cost_analysis.get('payback_period_months', 0)} months
        • Payback Period: {cost_analysis.get('roi_years', 0)} years
        """
        
        content.text = cost_text
    
    def _add_roadmap_slide(self, prs):
        """Add implementation roadmap slide"""
        slide_layout = prs.slide_layouts[1]
        slide = prs.slides.add_slide(slide_layout)
        
        title = slide.shapes.title
        title.text = "Implementation Roadmap"
        
        content = slide.placeholders[1]
        
        roadmap_text = """
        Phase 1: Foundation (Months 1-2)
        • Site assessments and readiness
        • Order and stage equipment
        • Deploy SD-WAN controllers
        
        Phase 2: Deployment (Months 3-5)
        • Install edge devices at all sites
        • Configure 5G failover links
        • Implement security policies
        
        Phase 3: Optimization (Months 6-7)
        • Enable application-aware routing
        • Deploy monitoring tools
        • Optimize path selection
        
        Phase 4: Operations (Month 8+)
        • 24/7 monitoring and support
        • Continuous optimization
        • Quarterly business reviews
        """
        
        content.text = roadmap_text
    
    def _add_recommendations_slide(self, prs, simulation_results):
        """Add recommendations slide"""
        slide_layout = prs.slide_layouts[1]
        slide = prs.slides.add_slide(slide_layout)
        
        title = slide.shapes.title
        title.text = "Recommendations & Next Steps"
        
        content = slide.placeholders[1]
        recommendations = simulation_results.get('recommendations', [])
        
        rec_text = "Recommended Actions:\n\n"
        for i, rec in enumerate(recommendations, 1):
            rec_text += f"{i}. {rec}\n\n"
        
        rec_text += "\nNext Steps:\n"
        rec_text += "• Schedule architecture review session\n"
        rec_text += "• Conduct POC at pilot site\n"
        rec_text += "• Finalize commercial terms\n"
        rec_text += "• Initiate deployment planning"
        
        content.text = rec_text