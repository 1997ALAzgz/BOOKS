import streamlit as st
import PyPDF2
from gtts import gTTS
import io

st.set_page_config(page_title="PDF a Audio", page_icon="🎧", layout="centered")

st.title("🎧 Lector de PDF (Estilo Audible)")
st.markdown("Automatiza tu lectura diaria. Sube un PDF y escúchalo mientras trabajas o viajas.")

uploaded_file = st.file_uploader("Sube tu archivo PDF aquí", type="pdf")

if uploaded_file is not None:
    try:
        # Extraer texto del PDF
        pdf_reader = PyPDF2.PdfReader(uploaded_file)
        text = ""
        for page in pdf_reader.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted + " "

        if not text.strip():
            st.error("No se pudo extraer texto. Asegúrate de que el PDF no sea una imagen escaneada.")
        else:
            st.success(f"¡Texto extraído con éxito! ({len(text)} caracteres)")

            with st.expander("Ver una muestra del texto"):
                st.write(text[:1000] + "... [Texto truncado]")

            # Opciones de audio
            lang = st.selectbox("Selecciona el idioma del texto:", ["es", "en", "fr", "de", "it"])

            if st.button("Generar Audio"):
                with st.spinner("Convirtiendo texto a voz... Esto puede tomar unos segundos."):
                    # Generar audio con gTTS
                    tts = gTTS(text=text, lang=lang, slow=False)

                    # Guardar en memoria
                    audio_fp = io.BytesIO()
                    tts.write_to_fp(audio_fp)
                    audio_fp.seek(0)

                    st.success("¡Tu audio está listo!")

                    # Reproductor de audio
                    st.audio(audio_fp, format='audio/mp3')

                    # Botón de descarga
                    st.download_button(
                        label="Descargar MP3",
                        data=audio_fp,
                        file_name=f"audiobook_{uploaded_file.name.replace('.pdf', '')}.mp3",
                        mime="audio/mp3"
                    )

    except Exception as e:
        st.error(f"Ocurrió un error al procesar el archivo: {str(e)}")
