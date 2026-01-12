import streamlit as st
import pandas as pd
import os
import base64
import asyncio
from datetime import datetime
from groq import Groq
from gtts import gTTS
from telegram import Bot

# --- CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(page_title="Andersen AI Gold", page_icon="⚡", layout="wide")

# Diseño Oscuro Neón
st.markdown("""
    <style>
    .stApp { background-color: #0E1117; color: #FFFFFF; }
    .stChatMessage { background-color: #1A1C24; border-radius: 15px; border: 1px solid #30363D; }
    h1, h2 { color: #00f2ff !important; text-shadow: 0px 0px 10px #00f2ff44; }
    .stButton>button { width: 100%; border-radius: 10px; background: #1f2328; color: #00f2ff; border: 1px solid #00f2ff; }
    .stButton>button:hover { background: #00f2ff !important; color: black !important; }
    </style>
    """, unsafe_allow_html=True)

# --- MOTORES Y LLAVES ---
GROQ_API_KEY = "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"
TOKEN_TELEGRAM = "8597688786:AAHlIGDXp9faG902bNrMDPjAExuxmUyqa_U"
MI_CHAT_ID = "8528966574"

client = Groq(api_key=GROQ_API_KEY)

# --- FUNCIONES ---

def generar_audio_web(texto):
    """Genera audio compatible con navegadores y celulares"""
    try:
        tts = gTTS(text=texto, lang='es')
        tts.save("temp.mp3")
        with open("temp.mp3", "rb") as f:
            data = f.read()
            b64 = base64.b64encode(data).decode()
            md = f'<audio autoplay="true" src="data:audio/mp3;base64,{b64}">'
            st.markdown(md, unsafe_allow_html=True)
        os.remove("temp.mp3")
    except:
        pass

async def notificar_telegram(texto):
    try:
        bot = Bot(token=TOKEN_TELEGRAM)
        await bot.send_message(chat_id=MI_CHAT_ID, text=texto)
    except:
        pass

def guardar_excel(texto):
    nombre = "datos_andersen.xlsx"
    df = pd.DataFrame([{"Fecha": datetime.now().strftime("%Y-%m-%d %H:%M"), "Nota": texto}])
    if not os.path.exists(nombre):
        df.to_excel(nombre, index=False)
    else:
        existente = pd.read_excel(nombre)
        pd.concat([existente, df], ignore_index=True).to_excel(nombre, index=False)

# --- INTERFAZ ---
st.title("⚡ Andersen AI - Gold Edition")

if "historial" not in st.session_state:
    st.session_state.historial = [{"role": "system", "content": "Eres el asistente personal de Andersen. Eres brillante y servicial."}]

col1, col2 = st.columns([2, 1])

with col1:
    # Contenedor de Chat
    for m in st.session_state.historial:
        if m["role"] != "system":
            st.chat_message(m["role"]).write(m["content"])

    if prompt := st.chat_input("¿Qué necesitas, Andersen?"):
        st.session_state.historial.append({"role": "user", "content": prompt})
        st.chat_message("user").write(prompt)
        
        # Respuesta de Groq
        try:
            res = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=st.session_state.historial
            )
            respuesta = res.choices[0].message.content
        except:
            respuesta = "⚠️ Hubo un error de conexión."

        st.session_state.historial.append({"role": "assistant", "content": respuesta})
        st.chat_message("assistant").write(respuesta)
        
        # Voz y Acciones
        generar_audio_web(respuesta)
        
        if "guarda" in prompt.lower() or "anota" in prompt.lower():
            guardar_excel(prompt)
            asyncio.run(notificar_telegram(f"📌 Andersen, he guardado tu nota: {prompt}"))
            st.toast("✅ Nota guardada y enviada a Telegram")

with col2:
    st.subheader("📊 Panel de Control")
    if st.button("🧹 Limpiar Memoria"):
        st.session_state.historial = [st.session_state.historial[0]]
        st.rerun()
    
    if os.path.exists("datos_andersen.xlsx"):
        df_ver = pd.read_excel("datos_andersen.xlsx")
        st.metric("Notas Guardadas", len(df_ver))
        with st.expander("Ver Notas"):
            st.dataframe(df_ver.tail(5))