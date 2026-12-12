import io
import os
import tempfile
import pyttsx3
import streamlit as st

st.set_page_config(page_title="Texto para Áudio (TTS)", layout="centered")

def listar_vozes():
    engine = pyttsx3.init()
    vozes = engine.getProperty("voices")
    engine.stop()
    return {v.name: v.id for v in vozes}

def gerar_audio_wav(texto, voice_id, velocidade):
    engine = pyttsx3.init()
    engine.setProperty("voice", voice_id)
    engine.setProperty("rate", velocidade)

    # Salva temporariamente em WAV para o player do navegador reproduzir
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
        caminho_temp = tmp.name

    engine.save_to_file(texto, caminho_temp)
    engine.runAndWait()
    engine.stop()

    with open(caminho_temp, "rb") as f:
        audio_bytes = f.read()

    os.remove(caminho_temp)
    return audio_bytes

# --- INTERFACE ---
st.title("🔊 Conversor de Texto para Áudio")

vozes_disponiveis = listar_vozes()
voz_selecionada = st.selectbox("Selecione a voz do sistema:", list(vozes_disponiveis.keys()))
velocidade = st.slider("Velocidade da fala (palavras/min)", min_value=100, max_value=300, value=180)
texto_usuario = st.text_area("Digite o texto que deseja ouvir:", height=150, placeholder="Ex: Olá, seu chamado foi registrado com sucesso.")

if st.button("▶️ Gerar e Reproduzir Áudio"):
    if not texto_usuario.strip():
        st.warning("Digite algum texto antes de reproduzir.")
    else:
        with st.spinner("Sintetizando voz..."):
            audio_wav = gerar_audio_wav(
                texto=texto_usuario,
                voice_id=vozes_disponiveis[voz_selecionada],
                velocidade=velocidade
            )
            st.audio(audio_wav, format="audio/wav", autoplay=True)
            st.download_button(
                label="⬇️ Baixar áudio (.wav)",
                data=audio_wav,
                file_name="voz_sintetizada.wav",
                mime="audio/wav"
            )

