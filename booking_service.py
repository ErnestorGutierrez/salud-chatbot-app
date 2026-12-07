import json
import os
import smtplib
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path

DATA_PATH = Path("data/turnos.json")


def cargar_turnos() -> list[dict]:
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    if not DATA_PATH.exists():
        DATA_PATH.write_text("[]", encoding="utf-8")
        return []
    return json.loads(DATA_PATH.read_text(encoding="utf-8"))


def guardar_turno(datos: dict) -> dict:
    turnos = cargar_turnos()
    registro = {
        "id": len(turnos) + 1,
        "paciente": datos.get("paciente", "No especificado"),
        "contacto": datos.get("contacto", "No especificado"),
        "especialidad": datos.get("especialidad", "Medicina General"),
        "fecha_hora": datos.get("fecha_hora", "Por confirmar"),
        "estado": "Confirmado",
        "creado_en": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    turnos.append(registro)
    DATA_PATH.write_text(json.dumps(turnos, indent=2, ensure_ascii=False), encoding="utf-8")
    return registro


def enviar_notificacion_correo(turno: dict) -> tuple[bool, str]:
    contacto = turno.get("contacto", "")
    if "@" not in contacto:
        return True, f"Turno registrado para contacto ({contacto}). Listo para gestión/envío por WhatsApp."

    smtp_server = os.getenv("SMTP_SERVER")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    smtp_email = os.getenv("SMTP_EMAIL")
    smtp_password = os.getenv("SMTP_PASSWORD")

    if not all([smtp_server, smtp_email, smtp_password]) or smtp_password == "tu_contrasena":
        return True, "Turno guardado en el sistema (simulación de correo activa; configura SMTP real para envío directo)."

    cuerpo = f"""
Hola {turno['paciente']},

Tu turno médico ha sido registrado con éxito:
- Especialidad: {turno['especialidad']}
- Fecha y hora: {turno['fecha_hora']}
- Código de reserva: #{turno['id']}

Nota: Mensaje automático generado por el sistema de atención médica.
"""
    msg = MIMEMultipart()
    msg["From"] = smtp_email
    msg["To"] = contacto
    msg["Subject"] = f"Confirmación de turno médico #{turno['id']} - {turno['especialidad']}"
    msg.attach(MIMEText(cuerpo, "plain", "utf-8"))

    try:
        with smtplib.SMTP(smtp_server, smtp_port, timeout=10) as server:
            server.starttls()
            server.login(smtp_email, smtp_password)
            server.send_message(msg)
        return True, f"Correo de confirmación enviado a {contacto}."
    except Exception as e:
        return False, f"Turno guardado, pero no se pudo enviar el correo: {e}"