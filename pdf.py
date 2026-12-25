import io
from datetime import datetime, timedelta, timezone
from xml.sax.saxutils import escape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

def crear_pdf(nombre, contacto, mensaje):
    salida = io.BytesIO()
    e = getSampleStyleSheet()
    ahora = datetime.now(timezone(timedelta(hours=-6)))  # hora de El Salvador
    partes = [Paragraph("Casa Rivas - Solicitud de cotización", e["Title"]),
              Paragraph(f"Fecha: {ahora:%d/%m/%Y %H:%M}", e["Normal"]),
              Paragraph(f"Cliente: {escape(nombre)}", e["Normal"]),
              Paragraph(f"Contacto: {escape(contacto)}", e["Normal"]), Spacer(1, 16)]
    partes += [Paragraph(escape(l) or "&nbsp;", e["Normal"]) for l in mensaje.splitlines()]
    partes += [Spacer(1, 24), Paragraph("Precios estimados. Proyecto de práctica.", e["Italic"])]
    SimpleDocTemplate(salida, title="Cotización").build(partes)
    return salida.getvalue()
