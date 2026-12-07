import streamlit as st
from ai_service import extraer_datos_turno, generar_respuesta_ia, limpiar_bloque_turno
from booking_service import cargar_turnos, enviar_notificacion_correo, guardar_turno

st.set_page_config(page_title="Asistente Médico y Turnos", page_icon="🩺", layout="wide")

st.title("🩺 Asistente Inteligente de Atención Médica")
st.caption("Orientación médica informativa, agendamiento automatizado de turnos y panel de control")

if "chat_history" not in st.session_state:
    st.session_state.chat_history = [
        {
            "role": "assistant",
            "content": "¡Hola! Soy tu asistente médico virtual. Puedo orientarte sobre consultas generales o ayudarte a agendar un turno médico. ¿En qué te puedo ayudar hoy?",
        }
    ]

tab_chat, tab_panel = st.tabs(["💬 Chat y Agendamiento", "📊 Panel de Turnos"])

with tab_chat:
    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    pregunta = st.chat_input("Escribe tu consulta o pide agendar un turno...")
    if pregunta:
        st.session_state.chat_history.append({"role": "user", "content": pregunta})
        with st.chat_message("user"):
            st.markdown(pregunta)

        with st.chat_message("assistant"):
            with st.spinner("Consultando al asistente..."):
                try:
                    respuesta_cruda = generar_respuesta_ia(st.session_state.chat_history)
                except Exception as e:
                    st.error(f"Error al conectar con la API de IA: {e}")
                    st.stop()

                datos_turno = extraer_datos_turno(respuesta_cruda)
                respuesta_limpia = limpiar_bloque_turno(respuesta_cruda)

                st.markdown(respuesta_limpia)

                if datos_turno:
                    turno_creado = guardar_turno(datos_turno)
                    ok, detalle_envio = enviar_notificacion_correo(turno_creado)
                    st.success(
                        f"Turno #{turno_creado['id']} agendado para {turno_creado['paciente']} "
                        f"({turno_creado['especialidad']} - {turno_creado['fecha_hora']})."
                    )
                    if ok:
                        st.info(detalle_envio)
                    else:
                        st.warning(detalle_envio)

        st.session_state.chat_history.append({"role": "assistant", "content": respuesta_limpia})

with tab_panel:
    turnos = cargar_turnos()
    col1, col2 = st.columns(2)
    col1.metric("Total de turnos registrados", len(turnos))
    especialidades = [t["especialidad"] for t in turnos]
    top_esp = max(set(especialidades), key=especialidades.count) if especialidades else "Sin datos"
    col2.metric("Especialidad más solicitada", top_esp)

    st.subheader("Listado de turnos")
    if turnos:
        st.dataframe(turnos, use_container_width=True)
    else:
        st.info("Aún no hay turnos agendados. Solicita uno en la pestaña de chat.")