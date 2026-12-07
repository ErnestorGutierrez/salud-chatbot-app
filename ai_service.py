import json
import os
import re
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.getenv("LLM_API_KEY"),
    base_url=os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1"),
)

MODEL_NAME = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")

SYSTEM_PROMPT = """
Eres un asistente virtual de atencion medica orientado a informar y ayudar a agendar turnos.
Reglas:
1. Responde en espanol, de forma clara, empatica y ordenada.
2. Aclara siempre que tus respuestas son informativas/orientativas y no reemplazan una consulta medica presencial ni diagnostican enfermedades. Si mencionan sintomas graves o urgencias, recomienda acudir de inmediato a emergencias.
3. Si el usuario desea agendar un turno y aun faltan datos, pidelos amablemente:
   - Nombre completo
   - Correo electronico o numero de WhatsApp
   - Especialidad (Medicina General, Pediatria, Dermatologia, Odontologia, Cardiologia)
   - Fecha y hora preferida
4. Cuando tengas TODOS esos datos confirmados por el usuario, confirma el turno en texto normal y agrega al final del mensaje exactamente estas etiquetas con el JSON dentro:
[TURNO_JSON]
{"paciente": "Nombre Apellido", "contacto": "correo@ejemplo.com o +51...", "especialidad": "Medicina General", "fecha_hora": "2026-12-10 10:00"}
[/TURNO_JSON]
"""


def generar_respuesta_ia(historial_mensajes: list[dict]) -> str:
    mensajes = [{"role": "system", "content": SYSTEM_PROMPT}] + historial_mensajes
    respuesta = client.chat.completions.create(
        model=MODEL_NAME,
        messages=mensajes,
        temperature=0.4,
    )
    return respuesta.choices[0].message.content or ""


def extraer_datos_turno(texto_respuesta: str) -> dict | None:
    patron = r"\[TURNO_JSON\]\s*(\{.*?\})\s*\[/TURNO_JSON\]"
    match = re.search(patron, texto_respuesta, re.DOTALL)
    if not match:
        return None
    try:
        return json.loads(match.group(1))
    except json.JSONDecodeError:
        return None


def limpiar_bloque_turno(texto_respuesta: str) -> str:
    return re.sub(r"\[TURNO_JSON\]\s*\{.*?\}\s*\[/TURNO_JSON\]", "", texto_respuesta, flags=re.DOTALL).strip()