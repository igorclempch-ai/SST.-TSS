import io
from gtts import gTTS
import streamlit as st
from faster_whisper import WhisperModel

st.set_page_config(page_title="Áudio ↔ Texto", layout="centered")

@st.cache_resource
def load_whisper():
    # Use "tiny" caso o plano gratuito do Render limite a memória RAM
    return WhisperModel("base", device="cpu", compute_type="int8")

whisper_model = load_whisper()

def transcrever_audio(audio_bytes):
    buffer = io.BytesIO(audio_bytes)
    segmentos, _ = whisper_model.transcribe(buffer, language="pt", beam_size=1)
    return " ".join([seg.text for seg in segmentos]).strip()

def gerar_audio_mp3(texto, lento=False):
    tts = gTTS(text=texto, lang="pt", slow=lento)
    buffer = io.BytesIO()
    tts.write_to_fp(buffer)
    buffer.seek(0)
    return buffer.read()

# --- INTERFACE NA MESMA TELA ---
st.title("🎙️ Áudio para Texto e Texto para Áudio")

# 1. ÁUDIO PARA TEXTO
st.header("1. Áudio para Texto")
audio_gravado = st.audio_input("Grave sua voz:")
arquivo_audio = st.file_uploader("Ou envie um arquivo de áudio", type=["wav", "mp3", "m4a", "ogg"])
fonte_audio = audio_gravado or arquivo_audio

texto_transcrito = ""
if fonte_audio is not None and st.button("📝 Transcrever Áudio"):
    with st.spinner("Transcrevendo..."):
        texto_transcrito = transcrever_audio(fonte_audio.getvalue())
        if texto_transcrito:
            st.success("Texto transcrito:")
            st.write(texto_transcrito)
        else:
            st.warning("Nenhuma fala foi detectada no áudio.")

st.divider()

# 2. TEXTO PARA ÁUDIO
st.header("2. Texto para Áudio")
velocidade_lenta = st.checkbox("Fala mais pausada (lenta)")
texto_usuario = st.text_area(
    "Digite o texto para ouvir:",
    value=texto_transcrito,
    height=130,
    placeholder="Digite aqui ou use o texto transcrito acima..."
)

if st.button("▶️ Gerar e Reproduzir Áudio"):
    if not texto_usuario.strip():
        st.warning("Digite algum texto antes de reproduzir.")
    else:
        with st.spinner("Gerando áudio..."):
            audio_mp3 = gerar_audio_mp3(texto_usuario, lento=velocidade_lenta)
            st.audio(audio_mp3, format="audio/mp3", autoplay=True)
            st.download_button(
                label="⬇️ Baixar áudio (.mp3)",
                data=audio_mp3,
                file_name="voz_sintetizada.mp3",
                mime="audio/mp3"
            )
