import streamlit as st
import PyPDF2
from gtts import gTTS
import io
import ebooklib
from ebooklib import epub
from bs4 import BeautifulSoup

st.set_page_config(page_title="PDF/EPUB a Audio", page_icon="🎧", layout="centered")

st.title("🎧 Lector de PDF y EPUB (Estilo Audible)")
st.markdown("Sube un PDF o EPUB y conviértelo en audiolibro para escucharlo desde cualquier dispositivo.")

file_type = st.radio("Tipo de archivo:", ["PDF", "EPUB"], horizontal=True)

uploaded_file = st.file_uploader("Sube tu archivo", type=["pdf", "epub"]) if file_type == "PDF" else st.file_uploader("Sube tu archivo EPUB", type=["epub"]) 


def extract_text_from_pdf(file):
    reader = PyPDF2.PdfReader(file)
    text = ""
    for page in reader.pages:
        extracted = page.extract_text()
        if extracted:
            text += extracted + " "
    return text


def extract_text_from_epub(file):
    book = epub.read_epub(file)
    all_text = []
    for item in book.get_items():
        if item.get_type() == ebooklib.ITEM_DOCUMENT:
            soup = BeautifulSoup(item.get_content(), "html.parser")
            all_text.append(soup.get_text())
    return " ".join(all_text)


if uploaded_file is not None:
    try:
        if file_type == "PDF":
            text = extract_text_from_pdf(uploaded_file)
        else:
            text = extract_text_from_epub(uploaded_file)

        if not text.strip():
            st.error("No se pudo extraer texto. Verifica que el archivo no sea solo imágenes o tenga DRM.")
        else:
            st.success(f"¡Texto extraído con éxito! ({len(text)} caracteres)")
            with st.expander("Ver una muestra del texto"):
                st.write(text[:1500] + "... [Texto truncado]")

            lang = st.selectbox("Idioma principal del texto:", ["es", "en", "fr", "de", "it"])   

            if st.button("Generar Audio"):
                with st.spinner("Convirtiendo texto a voz... Esto puede tardar unos segundos."):
                    tts = gTTS(text=text, lang=lang, slow=False)
                    audio_fp = io.BytesIO()
                    tts.write_to_fp(audio_fp)
                    audio_fp.seek(0)

                    st.success("¡Tu audiolibro está listo!")
                    st.audio(audio_fp, format="audio/mp3")
                    st.download_button(
                        label="Descargar MP3",
                        data=audio_fp,
                        file_name=f"audiobook_{uploaded_file.name.rsplit('.', 1)[0]}.mp3",
                        mime="audio/mp3",
                    )

    except Exception as e:
        st.error(f"Ocurrió un error al procesar el archivo: {str(e)}")
