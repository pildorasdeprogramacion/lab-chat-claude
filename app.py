"""
Laboratorio de Chat con Claude - Pildoras de Programacion

App academica en Streamlit para probar el API de Anthropic.
La API key se carga desde un archivo .env con python-dotenv.

Ejecutar con:  uv run streamlit run app.py
"""

import os

import streamlit as st
from dotenv import load_dotenv
from anthropic import Anthropic, APIError, AuthenticationError

load_dotenv()

MODELOS = {
    "Claude Haiku 4.5 (rapido y economico)": "claude-haiku-4-5-20251001",
    "Claude Sonnet 4.6 (equilibrado)": "claude-sonnet-4-6",
    "Claude Opus 4.6 (mas potente)": "claude-opus-4-6",
}

st.set_page_config(
    page_title="Lab Chat - Pildoras de Programacion",
    layout="centered",
    initial_sidebar_state="expanded",
)


def inyectar_estilos():
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;700&family=Inter:wght@400;500&display=swap');

        :root {
            --pill-dark: #0d0d0f;
            --pill-cream: #f4f1ea;
            --pill-accent: #e0524a;
        }

        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
        }

        .lab-header {
            font-family: 'Space Grotesk', sans-serif;
            font-weight: 700;
            font-size: 2rem;
            letter-spacing: -0.5px;
            margin-bottom: 0;
        }
        .lab-sub {
            color: #8a8a8a;
            font-size: 0.95rem;
            margin-top: 0.2rem;
        }
        .lab-badge {
            display: inline-block;
            background: var(--pill-accent);
            color: white;
            font-size: 0.7rem;
            font-weight: 700;
            padding: 2px 10px;
            border-radius: 999px;
            letter-spacing: 0.5px;
            text-transform: uppercase;
        }

        [data-testid="stChatMessage"] {
            position: relative;
            z-index: 1;
            backdrop-filter: blur(2px);
        }

        .stButton > button {
            font-family: 'Space Grotesk', sans-serif;
            font-weight: 500;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def barra_lateral():
    with st.sidebar:
        st.markdown("### Configuracion")

        modelo_nombre = st.selectbox("Modelo", list(MODELOS.keys()))
        modelo = MODELOS[modelo_nombre]

        temperatura = st.slider(
            "Temperatura",
            min_value=0.0,
            max_value=1.0,
            value=0.7,
            step=0.1,
        )

        system_prompt = st.text_area(
            "Instruccion de sistema",
            value="Eres un asistente util y didactico. Responde en espanol de forma clara.",
            height=100,
        )

        st.divider()

        st.markdown("#### Memoria de la conversacion")
        enviar_historial = st.checkbox(
            "Enviar el historial completo",
            value=True,
            help="Activado: se manda la lista completa de mensajes. Desactivado: se manda solo el ultimo mensaje del usuario.",
        )

        st.markdown("#### Modo de respuesta")
        usar_stream = st.checkbox(
            "Usar streaming",
            value=True,
            help="Activado: la respuesta llega poco a poco (stream). Desactivado: se espera la respuesta completa (batch).",
        )

        st.divider()

        st.markdown("#### Tecnicas avanzadas")
        prefill = st.text_input(
            "Prefilling de la respuesta",
            value="",
            placeholder="Ejemplo: {",
            help="Texto con el que el asistente empieza su respuesta.",
        )
        stop_sequence = st.text_input(
            "Stop sequence",
            value="",
            placeholder="Ejemplo: ###",
            help="El modelo deja de generar cuando aparece este texto.",
        )

        st.divider()
        if st.button("Limpiar conversacion", use_container_width=True):
            st.session_state.mensajes = []
            st.rerun()

        st.divider()
        st.caption("Pildoras de Programacion. La API key se carga desde el archivo .env")

    configuracion = {
        "modelo": modelo,
        "temperatura": temperatura,
        "system_prompt": system_prompt,
        "enviar_historial": enviar_historial,
        "usar_stream": usar_stream,
        "prefill": prefill,
        "stop_sequence": stop_sequence,
    }
    return configuracion


def construir_parametros(configuracion, mensajes):
    parametros = {
        "model": configuracion["modelo"],
        "max_tokens": 1024,
        "temperature": configuracion["temperatura"],
        "system": configuracion["system_prompt"],
        "messages": mensajes,
    }
    if configuracion["stop_sequence"].strip() != "":
        parametros["stop_sequences"] = [configuracion["stop_sequence"].strip()]
    return parametros


def enviar_solo_mensaje(client, configuracion, texto_usuario):
    """
    Envia UNICAMENTE el mensaje actual del usuario.
    El modelo no tiene contexto de mensajes anteriores, asi que pierde el historico.
    """
    mensajes = [{"role": "user", "content": texto_usuario}]

    if configuracion["prefill"].strip() != "":
        mensajes.append({"role": "assistant", "content": configuracion["prefill"]})

    return llamar_api(client, configuracion, mensajes)


def enviar_con_historial(client, configuracion, historial):
    """
    Envia la lista completa de mensajes (historial).
    Asi el modelo mantiene el contexto de toda la conversacion.
    """
    mensajes = []
    for mensaje in historial:
        mensajes.append({"role": mensaje["role"], "content": mensaje["content"]})

    if configuracion["prefill"].strip() != "":
        mensajes.append({"role": "assistant", "content": configuracion["prefill"]})

    return llamar_api(client, configuracion, mensajes)


def llamar_api(client, configuracion, mensajes):
    """
    Hace la llamada al API.
    Si usar_stream esta activo, devuelve un generador que entrega la respuesta por trozos.
    Si no, devuelve el texto completo de una vez (modo batch).
    """
    parametros = construir_parametros(configuracion, mensajes)

    if configuracion["usar_stream"]:
        def generador():
            with client.messages.stream(**parametros) as stream:
                for trozo in stream.text_stream:
                    yield trozo
        return generador()
    else:
        respuesta = client.messages.create(**parametros)
        return respuesta.content[0].text


def main():
    inyectar_estilos()

    st.markdown('<span class="lab-badge">Laboratorio</span>', unsafe_allow_html=True)
    st.markdown('<div class="lab-header">Chat con Claude</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="lab-sub">Pildoras de Programacion - prueba el API de Anthropic</div>',
        unsafe_allow_html=True,
    )
    st.write("")

    configuracion = barra_lateral()
    api_key = os.getenv("ANTHROPIC_API_KEY")

    if configuracion["enviar_historial"]:
        st.info("Memoria ACTIVADA: se envia la lista completa de mensajes.")
    else:
        st.warning("Memoria DESACTIVADA: se envia solo el ultimo mensaje del usuario.")

    if "mensajes" not in st.session_state:
        st.session_state.mensajes = []

    for mensaje in st.session_state.mensajes:
        with st.chat_message(mensaje["role"]):
            st.markdown(mensaje["content"])

    prompt = st.chat_input("Escribe tu mensaje...")

    if prompt:
        if not api_key:
            st.error("No se encontro la API key. Crea un archivo .env con: ANTHROPIC_API_KEY=tu_clave")
            st.stop()

        st.session_state.mensajes.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            try:
                client = Anthropic(api_key=api_key)

                if configuracion["enviar_historial"]:
                    resultado = enviar_con_historial(client, configuracion, st.session_state.mensajes)
                else:
                    resultado = enviar_solo_mensaje(client, configuracion, prompt)

                if configuracion["usar_stream"]:
                    respuesta = st.write_stream(resultado)
                else:
                    respuesta = resultado
                    st.markdown(respuesta)

                texto_final = respuesta
                if configuracion["prefill"].strip() != "":
                    texto_final = configuracion["prefill"] + respuesta

                st.session_state.mensajes.append({"role": "assistant", "content": texto_final})

            except AuthenticationError:
                st.error("API Key invalida. Revisa la clave en tu archivo .env.")
                st.session_state.mensajes.pop()
            except APIError as error:
                st.error(f"Error del API: {error}")
                st.session_state.mensajes.pop()
            except Exception as error:
                st.error(f"Error inesperado: {error}")
                st.session_state.mensajes.pop()


if __name__ == "__main__":
    main()
