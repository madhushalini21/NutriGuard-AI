"""Report generator for creating formatted health analysis reports."""

import json
from typing import Dict, Optional
from datetime import datetime

class ReportGenerator:
    """Generate formatted health analysis reports."""
    
    @staticmethod
    def generate_text_report(health_analysis: Dict,
                            recommendations: Optional[Dict] = None) -> str:
        """
        Generate a formatted text report.
        
        Args:
            health_analysis: Health analysis from HealthService
            recommendations: Optional recommendations from RecommendationService
            
        Returns:
            Formatted text report
        """
        report = []
        report.append("\n" + "="*70)
        report.append("🥗 NUTRIGUARD AI - HEALTH ANALYSIS REPORT")
        report.append("="*70)
        
        # Product Info
        report.append(f"\n📦 PRODUCT: {health_analysis.get('product_name', 'Unknown')}")
        report.append(f"📅 Analyzed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"🔢 Total Ingredients: {health_analysis.get('total_ingredients', 0)}")
        
        # Health Score
        report.append(f"\n{'─'*70}")
        report.append(f"📊 HEALTH SCORE: {health_analysis.get('health_score', 0)}/10")
        report.append(f"   {health_analysis.get('score_explanation', '')}")
        report.append(f"   Overall Risk: {health_analysis.get('overall_risk', 'Unknown')}")
        
        # Risk Assessment
        report.append(f"\n{'─'*70}")
        report.append("⚠️  RISK ASSESSMENT:")
        
        high_risk = health_analysis.get('high_risk_ingredients', [])
        if high_risk:
            report.append(f"\n   🔴 HIGH RISK ({len(high_risk)}):")
            for ingredient in high_risk:
                report.append(f"      • {ingredient}")
        
        medium_risk = health_analysis.get('medium_risk_ingredients', [])
        if medium_risk:
            report.append(f"\n   🟠 MEDIUM RISK ({len(medium_risk)}):")
            for ingredient in medium_risk:
                report.append(f"      • {ingredient}")
        
        low_risk = health_analysis.get('low_risk_ingredients', [])
        if low_risk:
            report.append(f"\n   🟢 LOW RISK ({len(low_risk)}):")
            for ingredient in low_risk:
                report.append(f"      • {ingredient}")
        
        # Disease Risks
        disease_risks = health_analysis.get('disease_risks', [])
        if disease_risks:
            report.append(f"\n{'─'*70}")
            report.append("🏥 DISEASE RISKS:")
            for risk in disease_risks:
                risk_level = risk.get('risk_level', 'Unknown')
                report.append(f"\n   • {risk.get('disease', 'Unknown').upper()}")
                report.append(f"     Risk Level: {risk_level}")
                report.append(f"     Reason: {risk.get('reason', '')}")
        
        # Key Concerns
        concerns = health_analysis.get('key_concerns', [])
        if concerns:
            report.append(f"\n{'─'*70}")
            report.append("⚡ KEY CONCERNS:")
            for concern in concerns:
                report.append(f"   • {concern}")
        
        # Positive Aspects
        positive = health_analysis.get('positive_aspects', [])
        if positive and positive != ["None identified"]:
            report.append(f"\n{'─'*70}")
            report.append("✅ POSITIVE ASPECTS:")
            for aspect in positive:
                report.append(f"   • {aspect}")
        
        # Main Recommendation
        report.append(f"\n{'─'*70}")
        report.append("💡 MAIN RECOMMENDATION:")
        report.append(f"   {health_analysis.get('recommendation', 'No recommendation available')}")
        
        # Better Alternatives
        alternatives = health_analysis.get('better_alternatives', [])
        if alternatives and alternatives != ["None identified"]:
            report.append(f"\n{'─'*70}")
            report.append("🔄 HEALTHIER ALTERNATIVES:")
            for alt in alternatives:
                report.append(f"   • {alt}")
        
        # Personalized Recommendations (if available)
        if recommendations:
            report.append(f"\n{'─'*70}")
            report.append("👤 PERSONALIZED RECOMMENDATIONS:")
            report.append(f"\n   {recommendations.get('personalized_recommendation', '')}")
            report.append(f"\n   Safe to Consume: {'✅ Yes' if recommendations.get('safe_to_consume') else '❌ No'}")
            report.append(f"   Recommended Frequency: {recommendations.get('frequency_suggestion', 'Unknown')}")
            report.append(f"   Suggested Portion: {recommendations.get('portion_recommendation', 'Unknown')}")
            report.append(f"   Best Time: {recommendations.get('when_to_consume', 'Anytime')}")
            
            modifications = recommendations.get('modifications_to_improve', [])
            if modifications:
                report.append(f"\n   Ways to Improve:")
                for mod in modifications:
                    report.append(f"      • {mod}")
        
        report.append(f"\n{'='*70}\n")
        
        return "\n".join(report)
    
    @staticmethod
    def generate_json_report(health_analysis: Dict,
                            recommendations: Optional[Dict] = None) -> str:
        """
        Generate a JSON formatted report.
        
        Args:
            health_analysis: Health analysis from HealthService
            recommendations: Optional recommendations from RecommendationService
            
        Returns:
            JSON formatted report
        """
        report = {
            "timestamp": datetime.now().isoformat(),
            "health_analysis": health_analysis,
            "personalized_recommendations": recommendations
        }
        
        return json.dumps(report, indent=2)
    
    @staticmethod
    def generate_summary_report(health_analysis: Dict) -> Dict:
        """
        Generate a summary report with key metrics.
        
        Args:
            health_analysis: Health analysis from HealthService
            
        Returns:
            Summary dictionary
        """
        high_risk_count = len(health_analysis.get('high_risk_ingredients', []))
        medium_risk_count = len(health_analysis.get('medium_risk_ingredients', []))
        low_risk_count = len(health_analysis.get('low_risk_ingredients', []))
        health_score = health_analysis.get('health_score', 0)
        
        # Determine overall verdict
        if health_score >= 8:
            verdict = "✅ EXCELLENT"
        elif health_score >= 6:
            verdict = "⚠️ GOOD"
        elif health_score >= 4:
            verdict = "⚠️⚠️ FAIR"
        else:
            verdict = "❌ POOR"
        
        return {
            "product_name": health_analysis.get('product_name', 'Unknown'),
            "health_score": health_score,
            "verdict": verdict,
            "overall_risk": health_analysis.get('overall_risk', 'Unknown'),
            "ingredient_summary": {
                "high_risk": high_risk_count,
                "medium_risk": medium_risk_count,
                "low_risk": low_risk_count,
                "total": high_risk_count + medium_risk_count + low_risk_count
            },
            "disease_risk_count": len(health_analysis.get('disease_risks', [])),
            "recommendation": health_analysis.get('recommendation', ''),
            "analyzed_at": datetime.now().isoformat()
        }
    
    @staticmethod
    def generate_comparison_report(products: list) -> str:
        """
        Generate a comparison report for multiple products.
        
        Args:
            products: List of health analysis dictionaries
            
        Returns:
            Formatted comparison report
        """
        report = []
        report.append("\n" + "="*70)
        report.append("🥗 NUTRIGUARD AI - PRODUCT COMPARISON REPORT")
        report.append("="*70)
        
        # Sort by health score
        sorted_products = sorted(products, 
                                key=lambda x: x.get('health_score', 0), 
                                reverse=True)
        
        report.append("\n📊 RANKING BY HEALTH SCORE:\n")
        
        for idx, product in enumerate(sorted_products, 1):
            name = product.get('product_name', 'Unknown')
            score = product.get('health_score', 0)
            risk = product.get('overall_risk', 'Unknown')
            
            score_bar = "█" * int(score) + "░" * (10 - int(score))
            
            report.append(f"{idx}. {name}")
            report.append(f"   Score: {score}/10  [{score_bar}]  ({risk} risk)")
            report.append("")
        
        report.append("="*70 + "\n")
        
        return "\n".join(report)
    
    @staticmethod
    def get_quick_verdict(health_score: float) -> str:
        """Get a quick verdict based on health score."""
        if health_score >= 8.5:
            return "✅ Excellent Choice"
        elif health_score >= 7:
            return "✅ Good Choice"
        elif health_score >= 5:
            return "⚠️ Acceptable in Moderation"
        elif health_score >= 3:
            return "⚠️ Consume Occasionally"
        else:
            return "❌ Avoid Regular Consumption"
