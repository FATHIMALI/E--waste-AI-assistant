from typing import Dict, List

class OutputFormatter:
    """Formats the RAG output into readable format"""
    
    @staticmethod
    def format_for_display(result: Dict) -> str:
        """Format result for display in dashboard"""
        
        output = []
        output.append("=" * 60)
        output.append("📱 DEVICE IDENTIFICATION")
        output.append("=" * 60)
        output.append(f"Device Type: {result.get('device_type', 'Unknown')}")
        output.append(f"Hazard Level: {result.get('hazard_level', 'Unknown')}")
        output.append(f"Hazard Materials: {', '.join(result.get('hazard_materials', []))}")
        output.append("")
        
        output.append("=" * 60)
        output.append("♻️ DISPOSAL RECOMMENDATIONS")
        output.append("=" * 60)
        output.append(f"Method: {result.get('disposal_method', 'Contact authorized recycler')}")
        output.append(f"Recycling: {result.get('recycling_recommendation', 'Recycle responsibly')}")
        output.append("")
        
        output.append("=" * 60)
        output.append("📜 REGULATIONS")
        output.append("=" * 60)
        for i, reg in enumerate(result.get('regulations', [])[:3], 1):
            output.append(f"{i}. {reg[:150]}...")
        output.append("")
        
        return "\n".join(output)
    
    @staticmethod
    def format_analytics(stats: Dict) -> Dict:
        """Format analytics for dashboard"""
        return {
            "total_devices": stats.get('total_devices', 0),
            "categories": stats.get('categories', {}),
            "hazard_distribution": stats.get('hazard_distribution', {}),
            "top_brands": stats.get('brands', {}),
            "avg_carbon": stats.get('avg_carbon', 0),
            "recycling_rate": stats.get('recycling_rate', 0)
        }