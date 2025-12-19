import mysql.connector
from config import DB_HOST, DB_USER, DB_PASSWORD, DB_NAME
from openpyxl import Workbook
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from io import BytesIO

def get_db_connection():
    return mysql.connector.connect(
        host=DB_HOST, user=DB_USER, password=DB_PASSWORD, database=DB_NAME
    )

def export_to_excel(recruits, filename):
    wb = Workbook()
    ws = wb.active
    headers = ['Prénom', 'Nom', 'Adresse', 'Date de Naissance', 'Lieu de Naissance', 'Taille (m)', 'Groupe Sanguin', 'État', 'Téléphone', 'Numéro CNI']
    if recruits and 'zone_name' in recruits[0]:
        headers.insert(0, 'Zone')
    ws.append(headers)
    for recruit in recruits:
        row = [
            recruit['first_name'], recruit['last_name'], recruit['address'],
            recruit['dob'].strftime('%d/%m/%Y'), recruit['birthplace'], recruit['height'],
            recruit['blood_group'], recruit['status'], recruit['phone'], recruit['id_card']
        ]
        if 'zone_name' in recruit:
            row.insert(0, recruit['zone_name'])
        ws.append(row)
    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer

def export_to_pdf(recruits, filename):
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    y = height - 50
    c.drawString(100, y, 'Liste des Recrues')
    y -= 30
    headers = ['Prénom', 'Nom', 'Adresse', 'DOB', 'Lieu Naiss.', 'Taille', 'Groupe Sang.', 'État', 'Tel', 'ID Card']
    if recruits and 'zone_name' in recruits[0]:
        headers.insert(0, 'Zone')
    x_offsets = [50 + i*60 for i in range(len(headers))]  # Adjusted width for more columns
    for i, header in enumerate(headers):
        c.drawString(x_offsets[i], y, header)
    y -= 20
    for recruit in recruits:
        values = [
            recruit['first_name'], recruit['last_name'], recruit['address'][:20],
            recruit['dob'].strftime('%d/%m/%Y'), recruit['birthplace'][:10],
            str(recruit['height']), recruit['blood_group'], recruit['status'],
            recruit['phone'], recruit['id_card']
        ]
        if 'zone_name' in recruit:
            values.insert(0, recruit['zone_name'][:10])  # Truncate if needed
        for i, value in enumerate(values):
            c.drawString(x_offsets[i], y, value)
        y -= 20
        if y < 50:
            c.showPage()
            y = height - 50
    c.save()
    buffer.seek(0)
    return buffer