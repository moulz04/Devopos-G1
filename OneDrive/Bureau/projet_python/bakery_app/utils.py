from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from io import BytesIO

def export_to_pdf(data, title):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    # Titre
    p = Paragraph(f"<b>{title}</b>", styles['Title'])
    story.append(p)
    
    # Tableau des données (ex. liste de dicts)
    if data:
        headers = list(data[0].keys())
        table_data = [headers] + [[row[key] for key in headers] for row in data]
        t = Table(table_data)
        t.setStyle(TableStyle([('BACKGROUND', (0,0), (-1,0), colors.grey),
                               ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
                               ('ALIGN', (0,0), (-1,-1), 'CENTER'),
                               ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                               ('FONTSIZE', (0,0), (-1,0), 14),
                               ('BOTTOMPADDING', (0,0), (-1,0), 12),
                               ('BACKGROUND', (0,1), (-1,-1), colors.beige),
                               ('GRID', (0,0), (-1,-1), 1, colors.black)]))
        story.append(t)
    
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()