from fpdf import FPDF
import tempfile
import os

class PDF(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 15)
        self.cell(0, 10, 'InsurX Risk Assessment Report', 0, 1, 'C')
        self.ln(10)

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

def generate_assessment_pdf(assessment_data: dict) -> str:
    """
    Generates a PDF report for the given assessment data.
    Returns the path to the temporary PDF file.
    """
    pdf = PDF()
    pdf.add_page()
    
    # Title & Metadata
    pdf.set_font("Arial", size=12)
    pdf.cell(200, 10, txt=f"Location: {assessment_data.get('location')}", ln=1)
    pdf.cell(200, 10, txt=f"Date: {assessment_data.get('createdAt', '').split('T')[0]}", ln=1)
    pdf.cell(200, 10, txt=f"Property Value: ${assessment_data.get('propertyValue', 0):,.2f}", ln=1)
    pdf.ln(10)

    # Scores
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(200, 10, txt="Risk Scores", ln=1)
    pdf.set_font("Arial", size=11)
    
    # We might have stored individual scores in columns, or in a JSON blob. 
    # Based on schema, we have specific columns: riskScore, hazardScore, exposureScore.
    # Note: The new AI service returns a 'weighted_risk_score' which we might map to 'riskScore'.
    # For now, let's display what we have in the DB record.
    
    pdf.cell(200, 8, txt=f"Overall Risk Score: {assessment_data.get('riskScore', 0):.1f}/100", ln=1)
    pdf.cell(200, 8, txt=f"Hazard Score: {assessment_data.get('hazardScore', 0):.1f}/100", ln=1)
    pdf.cell(200, 8, txt=f"Exposure Score: {assessment_data.get('exposureScore', 0):.1f}/100", ln=1)
    pdf.ln(10)

    # Detailed Analysis
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(200, 10, txt="Actuary Analysis", ln=1)
    pdf.set_font("Arial", size=11)
    
    analysis_text = assessment_data.get('aiAnalysis', 'No analysis available.')
    
    # Multi_cell for text wrapping
    pdf.multi_cell(0, 8, txt=analysis_text)
    
    # Save to temp file
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
    pdf.output(temp_file.name)
    return temp_file.name
