import streamlit as st
import pandas as pd
import os
import base64
import asyncio
from datetime import datetime
from groq import Groq
from gtts import gTTS
from telegram import Bot

# --- CONFIGURACIÓN ---
st.set_page_config(page_title="Andersen AI Gold", page_icon="⚡")

# Estilo Neón
st.markdown("""
    <style>
    .stApp { background-color: #0E1117; color: #FFFFFF; }
    .stChatMessage { background-color: #1A1C24; border-radius: 15px; }
    h1 { color: #00f2ff !important; }
    </style>
    """, unsafe_allow_html=True)

# --- MOTORES (Tus llaves ya configuradas) ---
client = Groq(api_key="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")
TOKEN_TELEGRAM = "8597688786:AAHlIGDXp9faG902bNrMDPjAExuxmUyqa_U"
CHAT_ID = "8528966574"

# --- FUNCIÓN DE VOZ (Compatible con Celular/Web) ---
def hablar(texto):
    try:
        tts = gTTS(text=texto, lang='es')
        tts.save("v.mp3")
        with open("v.mp3", "rb") as f:
            data = f.read()
            b64 = base64.b64encode(data).decode()
            audio_html = f'<audio autoplay="true" src="data:audio/mp3;base64,{b64}">'
            st.markdown(audio_html, unsafe_allow_html=True)
        os.remove("v.mp3")
    except: pass

async def tel_enviar(txt):
    try: await Bot(token=TOKEN_TELEGRAM).send_message(chat_id=CHAT_ID, text=txt)
    except: pass

# --- CHAT ---
st.title("⚡ Andersen AI")

if "m" not in st.session_state: st.session_state.m = []

for msg in st.session_state.m:
    with st.chat_message(msg["role"]): st.write(msg["content"])

if p := st.chat_input("Dime algo..."):
    st.session_state.m.append({"role": "user", "content": p})
    with st.chat_message("user"): st.write(p)
    
    # Groq
    res = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": p}]
    )
    r = res.choices[0].message.content
    
    with st.chat_message("assistant"):
        st.write(r)
        hablar(r)
    
    st.session_state.m.append({"role": "assistant", "content": r})

    if "guarda" in p.lower():
        asyncio.run(tel_enviar(f"📌 Andersen guardó: {p}"))
        st.toast("Enviado a Telegram")