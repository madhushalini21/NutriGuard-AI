"""PDF Report Generator for NutriGuard AI Analysis."""

import io
import base64
from datetime import datetime
from typing import Optional, Dict, List
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor, green, red, orange, blue, black, grey
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, 
    PageBreak, KeepTogether
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from reportlab.pdfgen import canvas


class PDFReportGenerator:
    """Generate professional PDF reports for NutriGuard AI analysis."""
    
    # Color definitions for risk levels
    COLOR_HIGH_RISK = HexColor("#DC143C")      # Crimson
    COLOR_MEDIUM_RISK = HexColor("#FF8C00")    # Dark Orange
    COLOR_LOW_RISK = HexColor("#228B22")       # Forest Green
    COLOR_HEADER = HexColor("#1E3A5F")         # Dark Blue
    COLOR_ACCENT = HexColor("#00A86B")         # Jade
    
    def __init__(self, filename: str = None):
        """
        Initialize PDF report generator.
        
        Args:
            filename: Optional output filename (if None, returns bytes)
        """
        self.filename = filename or "nutriguard_report.pdf"
        self.pagesize = letter
        self.width, self.height = self.pagesize
        
    def generate_report(self, 
                       health_analysis: Dict,
                       recommendations: Optional[Dict] = None,
                       image_path: Optional[str] = None,
                       ocr_text: Optional[str] = None,
                       return_bytes: bool = True) -> bytes or str:
        """
        Generate complete PDF report.
        
        Args:
            health_analysis: Health analysis data from HealthService
            recommendations: Optional personalized recommendations
            image_path: Path to uploaded food image
            ocr_text: Raw OCR extracted text
            return_bytes: If True, return bytes; if False, save to file
            
        Returns:
            PDF bytes or filename
        """
        # Create PDF buffer
        pdf_buffer = io.BytesIO() if return_bytes else None
        
        # Create document
        doc = SimpleDocTemplate(
            pdf_buffer if return_bytes else self.filename,
            pagesize=self.pagesize,
            rightMargin=0.5*inch,
            leftMargin=0.5*inch,
            topMargin=0.75*inch,
            bottomMargin=0.75*inch,
            title="NutriGuard AI Report"
        )
        
        # Build content
        story = []
        
        # Add header
        story.extend(self._create_header())
        
        # Add product info
        story.append(Spacer(1, 0.2*inch))
        story.extend(self._create_product_section(health_analysis))
        
        # Add image if available
        if image_path:
            story.append(Spacer(1, 0.2*inch))
            story.extend(self._create_image_section(image_path))
        
        # Add OCR text if available
        if ocr_text:
            story.append(Spacer(1, 0.2*inch))
            story.extend(self._create_ocr_section(ocr_text))
        
        # Add ingredient analysis
        story.append(Spacer(1, 0.2*inch))
        story.extend(self._create_ingredients_section(health_analysis))
        
        # Add health score visualization
        story.append(Spacer(1, 0.2*inch))
        story.extend(self._create_health_score_section(health_analysis))
        
        # Add disease risks if any
        if health_analysis.get('disease_risks'):
            story.append(Spacer(1, 0.2*inch))
            story.extend(self._create_disease_risks_section(health_analysis))
        
        # Add recommendations section
        story.append(Spacer(1, 0.2*inch))
        story.extend(self._create_recommendation_section(health_analysis, recommendations))
        
        # Add page break before detailed analysis
        story.append(PageBreak())
        
        # Add detailed analysis
        story.append(Spacer(1, 0.1*inch))
        story.extend(self._create_detailed_analysis_section(health_analysis))
        
        # Add footer
        story.append(Spacer(1, 0.3*inch))
        story.extend(self._create_footer())
        
        # Build PDF
        doc.build(story)
        
        if return_bytes:
            pdf_buffer.seek(0)
            return pdf_buffer.getvalue()
        else:
            return self.filename
    
    def _create_header(self) -> List:
        """Create PDF header section."""
        styles = getSampleStyleSheet()
        story = []
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=self.COLOR_HEADER,
            spaceAfter=6,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        story.append(Paragraph("🥗 NutriGuard AI", title_style))
        
        # Subtitle
        subtitle_style = ParagraphStyle(
            'CustomSubtitle',
            parent=styles['Normal'],
            fontSize=12,
            textColor=grey,
            alignment=TA_CENTER,
            spaceAfter=12
        )
        story.append(Paragraph("Health Analysis & Nutrition Report", subtitle_style))
        
        # Timestamp
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        time_style = ParagraphStyle(
            'TimeStyle',
            parent=styles['Normal'],
            fontSize=9,
            textColor=grey,
            alignment=TA_CENTER
        )
        story.append(Paragraph(f"Generated on {timestamp}", time_style))
        
        return story
    
    def _create_product_section(self, analysis: Dict) -> List:
        """Create product information section."""
        styles = getSampleStyleSheet()
        story = []
        
        heading_style = ParagraphStyle(
            'SectionHeading',
            parent=styles['Heading2'],
            fontSize=14,
            textColor=self.COLOR_HEADER,
            spaceAfter=6,
            fontName='Helvetica-Bold'
        )
        story.append(Paragraph("📦 Product Information", heading_style))
        
        # Product table
        product_data = [
            ["Product Name", analysis.get('product_name', 'Unknown')],
            ["Total Ingredients", str(analysis.get('total_ingredients', 0))],
            ["Analysis Date", datetime.now().strftime("%Y-%m-%d")],
        ]
        
        table = Table(product_data, colWidths=[2*inch, 4*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), self.COLOR_HEADER),
            ('TEXTCOLOR', (0, 0), (0, -1), 'white'),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 1, grey),
        ]))
        
        story.append(table)
        return story
    
    def _create_image_section(self, image_path: str) -> List:
        """Create image section."""
        styles = getSampleStyleSheet()
        story = []
        
        heading_style = ParagraphStyle(
            'SectionHeading',
            parent=styles['Heading2'],
            fontSize=14,
            textColor=self.COLOR_HEADER,
            spaceAfter=6,
            fontName='Helvetica-Bold'
        )
        story.append(Paragraph("📸 Uploaded Image", heading_style))
        
        try:
            img = Image(image_path, width=4*inch, height=3*inch)
            story.append(img)
        except Exception as e:
            error_style = ParagraphStyle(
                'ErrorStyle',
                parent=styles['Normal'],
                fontSize=10,
                textColor=red
            )
            story.append(Paragraph(f"Could not load image: {str(e)}", error_style))
        
        return story
    
    def _create_ocr_section(self, ocr_text: str) -> List:
        """Create OCR results section."""
        styles = getSampleStyleSheet()
        story = []
        
        heading_style = ParagraphStyle(
            'SectionHeading',
            parent=styles['Heading2'],
            fontSize=14,
            textColor=self.COLOR_HEADER,
            spaceAfter=6,
            fontName='Helvetica-Bold'
        )
        story.append(Paragraph("🔤 OCR Extracted Text", heading_style))
        
        # Truncate OCR text if too long
        ocr_display = ocr_text[:500] + "..." if len(ocr_text) > 500 else ocr_text
        
        ocr_style = ParagraphStyle(
            'OCRStyle',
            parent=styles['Normal'],
            fontSize=9,
            textColor=black,
            alignment=TA_JUSTIFY,
            spaceAfter=6,
            leftIndent=12
        )
        story.append(Paragraph(ocr_display, ocr_style))
        
        return story
    
    def _create_ingredients_section(self, analysis: Dict) -> List:
        """Create ingredients analysis section."""
        styles = getSampleStyleSheet()
        story = []
        
        heading_style = ParagraphStyle(
            'SectionHeading',
            parent=styles['Heading2'],
            fontSize=14,
            textColor=self.COLOR_HEADER,
            spaceAfter=6,
            fontName='Helvetica-Bold'
        )
        story.append(Paragraph("🧂 Ingredient Analysis", heading_style))
        
        # Prepare ingredient data
        ingredients_data = [["Ingredient", "Risk Level", "Status"]]
        
        # High risk
        for ing in analysis.get('high_risk_ingredients', []):
            ingredients_data.append([ing, "HIGH RISK", "⚠️"])
        
        # Medium risk
        for ing in analysis.get('medium_risk_ingredients', []):
            ingredients_data.append([ing, "MEDIUM RISK", "⚠️"])
        
        # Low risk
        for ing in analysis.get('low_risk_ingredients', []):
            ingredients_data.append([ing, "LOW RISK", "✓"])
        
        # Create table
        table = Table(ingredients_data, colWidths=[2.5*inch, 2*inch, 1*inch])
        
        # Style table
        table_style = [
            ('BACKGROUND', (0, 0), (-1, 0), self.COLOR_HEADER),
            ('TEXTCOLOR', (0, 0), (-1, 0), 'white'),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 1, grey),
        ]
        
        # Color code risk levels
        for idx, row in enumerate(ingredients_data[1:], 1):
            if "HIGH" in row[1]:
                table_style.append(('BACKGROUND', (1, idx), (1, idx), HexColor("#FFE6E6")))
                table_style.append(('TEXTCOLOR', (1, idx), (1, idx), self.COLOR_HIGH_RISK))
                table_style.append(('FONTNAME', (1, idx), (1, idx), 'Helvetica-Bold'))
            elif "MEDIUM" in row[1]:
                table_style.append(('BACKGROUND', (1, idx), (1, idx), HexColor("#FFE8CC")))
                table_style.append(('TEXTCOLOR', (1, idx), (1, idx), self.COLOR_MEDIUM_RISK))
                table_style.append(('FONTNAME', (1, idx), (1, idx), 'Helvetica-Bold'))
            else:
                table_style.append(('BACKGROUND', (1, idx), (1, idx), HexColor("#E6F5E6")))
                table_style.append(('TEXTCOLOR', (1, idx), (1, idx), self.COLOR_LOW_RISK))
                table_style.append(('FONTNAME', (1, idx), (1, idx), 'Helvetica-Bold'))
        
        table.setStyle(TableStyle(table_style))
        story.append(table)
        
        return story
    
    def _create_health_score_section(self, analysis: Dict) -> List:
        """Create health score visualization section."""
        styles = getSampleStyleSheet()
        story = []
        
        heading_style = ParagraphStyle(
            'SectionHeading',
            parent=styles['Heading2'],
            fontSize=14,
            textColor=self.COLOR_HEADER,
            spaceAfter=6,
            fontName='Helvetica-Bold'
        )
        story.append(Paragraph("📊 Health Score", heading_style))
        
        score = analysis.get('health_score', 0)
        max_score = 10
        
        # Score data
        score_data = [
            ["Your Score", f"{score}/{max_score}"],
            ["Assessment", analysis.get('score_explanation', '')],
            ["Overall Risk", analysis.get('overall_risk', 'Unknown')],
        ]
        
        table = Table(score_data, colWidths=[2*inch, 4*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), self.COLOR_HEADER),
            ('TEXTCOLOR', (0, 0), (0, -1), 'white'),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, grey),
        ]))
        
        story.append(table)
        
        # Visual score bar
        score_style = ParagraphStyle(
            'ScoreStyle',
            parent=styles['Normal'],
            fontSize=11,
            alignment=TA_CENTER,
            spaceAfter=6,
            textColor=self.COLOR_ACCENT,
            fontName='Helvetica-Bold'
        )
        
        filled = int(score)
        bar = "🟢" * filled + "⚪" * (10 - filled)
        story.append(Paragraph(bar, score_style))
        
        return story
    
    def _create_disease_risks_section(self, analysis: Dict) -> List:
        """Create disease risks section."""
        styles = getSampleStyleSheet()
        story = []
        
        heading_style = ParagraphStyle(
            'SectionHeading',
            parent=styles['Heading2'],
            fontSize=14,
            textColor=self.COLOR_HEADER,
            spaceAfter=6,
            fontName='Helvetica-Bold'
        )
        story.append(Paragraph("🏥 Disease Risks", heading_style))
        
        disease_risks = analysis.get('disease_risks', [])
        
        if not disease_risks:
            no_risk_style = ParagraphStyle(
                'NoRisk',
                parent=styles['Normal'],
                fontSize=10,
                textColor=self.COLOR_LOW_RISK,
                fontName='Helvetica-Bold'
            )
            story.append(Paragraph("✓ No significant disease risks identified", no_risk_style))
        else:
            # Create disease table
            disease_data = [["Disease", "Risk Level", "Reason"]]
            
            for risk in disease_risks:
                disease_data.append([
                    risk.get('disease', ''),
                    risk.get('risk_level', ''),
                    risk.get('reason', '')
                ])
            
            table = Table(disease_data, colWidths=[1.8*inch, 1.5*inch, 2.7*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), self.COLOR_HEADER),
                ('TEXTCOLOR', (0, 0), (-1, 0), 'white'),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('GRID', (0, 0), (-1, -1), 1, grey),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ]))
            
            story.append(table)
        
        return story
    
    def _create_recommendation_section(self, analysis: Dict, 
                                       recommendations: Optional[Dict] = None) -> List:
        """Create recommendation section."""
        styles = getSampleStyleSheet()
        story = []
        
        heading_style = ParagraphStyle(
            'SectionHeading',
            parent=styles['Heading2'],
            fontSize=14,
            textColor=self.COLOR_HEADER,
            spaceAfter=6,
            fontName='Helvetica-Bold'
        )
        story.append(Paragraph("💡 Recommendations", heading_style))
        
        # Main recommendation
        rec_text_style = ParagraphStyle(
            'RecStyle',
            parent=styles['Normal'],
            fontSize=10,
            alignment=TA_JUSTIFY,
            spaceAfter=6,
            leftIndent=12
        )
        
        main_rec = analysis.get('recommendation', 'No recommendation available')
        story.append(Paragraph(f"<b>Primary Recommendation:</b> {main_rec}", rec_text_style))
        
        # Personalized recommendations
        if recommendations:
            personalized = recommendations.get('personalized_recommendation', '')
            if personalized:
                story.append(Spacer(1, 0.1*inch))
                story.append(Paragraph(f"<b>Personalized Advice:</b> {personalized}", rec_text_style))
                
                # Frequency suggestion
                freq = recommendations.get('frequency_suggestion', 'Unknown')
                story.append(Paragraph(f"<b>Recommended Frequency:</b> {freq}", rec_text_style))
                
                # Portion recommendation
                portion = recommendations.get('portion_recommendation', '')
                if portion:
                    story.append(Paragraph(f"<b>Portion Size:</b> {portion}", rec_text_style))
        
        # Better alternatives
        alternatives = analysis.get('better_alternatives', [])
        if alternatives and alternatives != ["None identified"]:
            story.append(Spacer(1, 0.1*inch))
            story.append(Paragraph("<b>Healthier Alternatives:</b>", rec_text_style))
            
            for alt in alternatives[:5]:  # Limit to 5
                alt_style = ParagraphStyle(
                    'AltStyle',
                    parent=styles['Normal'],
                    fontSize=9,
                    leftIndent=24,
                    spaceAfter=3
                )
                story.append(Paragraph(f"• {alt}", alt_style))
        
        return story
    
    def _create_detailed_analysis_section(self, analysis: Dict) -> List:
        """Create detailed analysis section."""
        styles = getSampleStyleSheet()
        story = []
        
        heading_style = ParagraphStyle(
            'SectionHeading',
            parent=styles['Heading2'],
            fontSize=14,
            textColor=self.COLOR_HEADER,
            spaceAfter=6,
            fontName='Helvetica-Bold'
        )
        story.append(Paragraph("📋 Detailed Analysis", heading_style))
        
        detail_style = ParagraphStyle(
            'DetailStyle',
            parent=styles['Normal'],
            fontSize=9,
            alignment=TA_JUSTIFY,
            spaceAfter=6
        )
        
        # Key concerns
        concerns = analysis.get('key_concerns', [])
        if concerns:
            story.append(Paragraph("<b>Key Concerns:</b>", detail_style))
            for concern in concerns:
                story.append(Paragraph(f"• {concern}", detail_style))
            story.append(Spacer(1, 0.1*inch))
        
        # Positive aspects
        positive = analysis.get('positive_aspects', [])
        if positive and positive != ["None identified"]:
            story.append(Paragraph("<b>Positive Aspects:</b>", detail_style))
            for aspect in positive:
                story.append(Paragraph(f"• {aspect}", detail_style))
        
        return story
    
    def _create_footer(self) -> List:
        """Create PDF footer."""
        styles = getSampleStyleSheet()
        story = []
        
        footer_style = ParagraphStyle(
            'FooterStyle',
            parent=styles['Normal'],
            fontSize=8,
            textColor=grey,
            alignment=TA_CENTER
        )
        
        story.append(Paragraph("─" * 80, footer_style))
        story.append(Spacer(1, 0.05*inch))
        story.append(Paragraph(
            "This report is generated by NutriGuard AI and is for informational purposes only. "
            "Please consult with healthcare professionals for medical advice.",
            footer_style
        ))
        story.append(Spacer(1, 0.05*inch))
        story.append(Paragraph(
            f"© 2026 NutriGuard AI | www.nutriguard.ai",
            footer_style
        ))
        
        return story
