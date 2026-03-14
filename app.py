import streamlit as st
import PyPDF2
import re
from fpdf import FPDF
import io

# --- CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(page_title="JARVIS JURÍDICO v16", layout="centered")

# --- SISTEMA DE SEGURIDAD ---
CLAVE_SECRETA = "ARMANDO TRIPLE PAPITO 1"

if 'autenticado' not in st.session_state:
    st.session_state['autenticado'] = False

# Pantalla de Login
if not st.session_state['autenticado']:
    st.title("🔒 Acceso Restringido")
    st.warning("Debe ingresar la clave de seguridad autorizada para utilizar JARVIS.")
    
    clave_ingresada = st.text_input("Clave de acceso:", type="password")
    
    if st.button("Ingresar"):
        if clave_ingresada == CLAVE_SECRETA:
            st.session_state['autenticado'] = True
            st.rerun() # Recarga la página para mostrar la app
        else:
            st.error("❌ Clave incorrecta. Acceso denegado.")
    
    # Detiene la ejecución del resto del código si no está autenticado
    st.stop()

# --- ESTILOS PERSONALIZADOS (Se ejecutan solo si está autenticado) ---
st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Times+New+Roman&display=swap');
    html, body, [class*="css"] {{
        font-family: 'Times New Roman', Times, serif;
    }}
    .stApp {{ background-color: white; }}
    h1, h2, h3 {{ color: black; border-bottom: 3px solid #ffc106; }}
    .stButton>button {{ background-color: #ffc106; color: black; border-radius: 5px; font-weight: bold; border: 1px solid black; width: 100%; }}
    .stButton>button:hover {{ background-color: black; color: #ffc106; }}
    </style>
    """, unsafe_allow_html=True)

# --- FUNCIONES DE LÓGICA JURÍDICA ---
def extraer_datos_pdf(file):
    try:
        lector = PyPDF2.PdfReader(file)
        texto = "".join([lector.pages[i].extract_text().upper() + " " for i in range(min(len(lector.pages), 12))])
        texto = " ".join(texto.split())
        
        calidad = "ciudadano(a)"
        for k in ["PERIODISTA", "COMUNICADOR", "PRENSA", "RADIO", "REPORTERO", "COLUMNISTA", "LIBERTAD DE EXPRESIÓN"]:
            if k in texto:
                calidad = "periodista"
                break
        
        accionado = "NO IDENTIFICADO"
        for d in [r"ACCIONADO\s*:\s*([A-ZÁÉÍÓÚÑ\s]{3,100})", r"EN\s+CONTRA\s+DE\s+([A-ZÁÉÍÓÚÑ\s]{3,100})", r"CONTRA\s+([A-ZÁÉÍÓÚÑ\s]{3,100})"]:
            m = re.search(d, texto)
            if m: 
                accionado = m.group(1).strip()
                break
                
        derechos = "derechos fundamentales"
        m_der = re.search(r'DERECHOS\s+FUNDAMENTALES\s+A\s+(.*?)(?=\s+Y\s+QUE|Y\s+SE\s+ORDENE|\.\s|INSTAURÓ)', texto)
        if m_der: derechos = m_der.group(1).strip().lower()

        return {"nombre": file.name, "calidad": calidad, "accionado": accionado, "derechos": derechos}
    except Exception:
        return None

def generar_pdf_final(arq, lista_comp):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Times", 'B', 16)
    pdf.cell(0, 10, "REVISIÓN COMPARATIVA CONSOLIDADA", 0, 1, 'C')
    pdf.ln(5)

    pdf.set_fill_color(255, 193, 6)
    pdf.set_font("Times", 'B', 12)
    pdf.cell(0, 10, f"ESTÁNDAR BASE: {arq['nombre']}", 1, 1, 'L', True)
    pdf.set_font("Times", '', 11)
    pdf.multi_cell(0, 7, f"Calidad Requerida: {arq['calidad'].upper()}\nAccionado Base: {arq['accionado']}\nDerechos Base: {arq['derechos']}", 1)
    pdf.ln(10)

    for sent in lista_comp:
        razones = []
        if sent['calidad'] != arq['calidad']: razones.append("Calidad distinta")
        base_arq, base_sent = arq['accionado'].replace(" ", "").upper()[:7], sent['accionado'].replace(" ", "").upper()[:7]
        if base_arq not in base_sent and base_sent not in base_arq:
            razones.append("Accionado diferente")
        
        es_relevante = len(razones) == 0
        pdf.set_fill_color(210, 255, 210) if es_relevante else pdf.set_fill_color(255, 210, 210)
        
        pdf.set_font("Times", 'B', 11)
        pdf.cell(0, 10, f"SENTENCIA: {sent['nombre']} -> {'RELEVANTE' if es_relevante else 'EXCLUIDA'}", 1, 1, 'L', True)
        pdf.set_font("Times", '', 10)
        comentario = "RELEVANTE" if es_relevante else f"MOTIVO: {', '.join(razones)}."
        pdf.multi_cell(0, 6, f"Accionado detectado: {sent['accionado']}\nDerechos: {sent['derechos']}\n{comentario}\n", 1)
        pdf.ln(3)

    return pdf.output(dest='S').encode('latin-1')

# --- INTERFAZ DE USUARIO PRINCIPAL ---
st.title("🏛️ JARVIS JURÍDICO v16")
st.subheader("Análisis de Sentencias - Semillero de Derecho")

if st.button("Cerrar Sesión"):
    st.session_state['autenticado'] = False
    st.rerun()

st.info("Cargue primero la sentencia arquimédica para establecer los parámetros de comparación.")

archivo_arq = st.file_uploader("1. Subir Sentencia Arquimédica (PDF)", type=["pdf"], key="arq")

if archivo_arq:
    datos_arq = extraer_datos_pdf(archivo_arq)
    if datos_arq:
        st.success(f"Arquimédica Cargada: {datos_arq['nombre']}")
        with st.expander("Ver parámetros base"):
            st.write(f"**Calidad:** {datos_arq['calidad']}")
            st.write(f"**Accionado:** {datos_arq['accionado']}")
            st.write(f"**Derechos:** {datos_arq['derechos']}")

        archivos_comp = st.file_uploader("2. Subir Sentencias a Comparar (Seleccione varias)", type=["pdf"], accept_multiple_files=True)

        if archivos_comp:
            if st.button("🚀 INICIAR ANÁLISIS COMPARATIVO"):
                lista_resultados = []
                progreso = st.progress(0)
                
                for idx, f in enumerate(archivos_comp):
                    res = extraer_datos_pdf(f)
                    if res: lista_resultados.append(res)
                    progreso.progress((idx + 1) / len(archivos_comp))
                
                if lista_resultados:
                    pdf_bytes = generar_pdf_final(datos_arq, lista_resultados)
                    st.balloons()
                    st.download_button(
                        label="📥 DESCARGAR REVISIÓN COMPARATIVA",
                        data=pdf_bytes,
                        file_name="REVISIÓN_COMPARATIVA.pdf",
                        mime="application/pdf"
                    )
                else:
                    st.error("No se pudieron procesar los archivos.")