import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
from fpdf import FPDF # Pouzivame puvodni fpdf kvuli kompatibilite
import base64
import os
import tempfile
from io import BytesIO

# --- Konfigurace Stranky a Esteticke Upravy ---
st.set_page_config(
    page_title="Body na Kruznici",
    layout="centered",
)

# Esteticke upravy
st.markdown("""
<style>
.big-title {
    font-size: 36px;
    font-weight: bold;
    color: #1e90ff; /* Stredne modra barva pro nadpis */
    text-align: center;
    margin-bottom: 20px;
}
.stApp {
    background-color: #f0f8ff; /* Jemne modre pozadi cele appky (AliceBlue) */
}
</style>
""", unsafe_allow_html=True)

st.markdown('<p class="big-title">Webova Aplikace: Body na Kruznici</p>', unsafe_allow_html=True)
st.write("---")

# --- Postranni Panel pro Vstupy ---
st.sidebar.header("👤 Vase Udaje a Kontakt")
autor_jmeno = st.sidebar.text_input("Jmeno a Prijmeni", value="Tve Jmeno a Prijmeni")
autor_kontakt = st.sidebar.text_input("Kontakt (napr. e-mail)", value="tvuj.email@example.com")
st.sidebar.write("---")

st.sidebar.header("📐 Parametry Kruznice")
stred_x = st.sidebar.number_input("Stred X (jednotka: m)", value=0.0, step=0.1)
stred_y = st.sidebar.number_input("Stred Y (jednotka: m)", value=0.0, step=0.1)
polomer = st.sidebar.number_input("Polomer (R) (jednotka: m)", min_value=0.1, value=5.0, step=0.1)
pocet_bodu = st.sidebar.slider("Pocet bodu na kruznici", min_value=3, max_value=100, value=20)
barva_bodu = st.sidebar.color_picker("Barva bodu", '#FF4B4B') 
jednotka = st.sidebar.selectbox("Jednotka na osach", ("m", "cm", "km", "jednotka"))
st.sidebar.write("---")


# --- Funkce pro Vykresleni Kruznice a Bodu ---
def vykresli_kruznici_a_body(stred_x, stred_y, polomer, pocet_bodu, barva_bodu, jednotka):
    """Generuje Matplotlib figure s vykreslenim bodu na kruznici."""
    
    uhly = np.linspace(0, 2 * np.pi, pocet_bodu, endpoint=False)
    x_body = stred_x + polomer * np.cos(uhly)
    y_body = stred_y + polomer * np.sin(uhly)

    fig, ax = plt.subplots(figsize=(7, 7))

    ax.scatter(x_body, y_body, color=barva_bodu, label=f'{pocet_bodu} Bodu')
    ax.scatter(stred_x, stred_y, color='green', marker='X', s=200, label='Stred Kruznice')
    ax.text(stred_x, stred_y, f' S({stred_x}, {stred_y})', fontsize=12, color='green', verticalalignment='bottom')

    ax.set_xlabel(f'X-ova osa ({jednotka})', fontsize=12)
    ax.set_ylabel(f'Y-ova osa ({jednotka})', fontsize=12)
    ax.set_aspect('equal', adjustable='box') 
    
    max_range = max(np.abs([stred_x, stred_y])) + polomer
    ax.set_xlim(-max_range * 1.1, max_range * 1.1)
    ax.set_ylim(-max_range * 1.1, max_range * 1.1)
    
    ax.axhline(0, color='gray', linestyle='--', linewidth=0.8, zorder=0)
    ax.axvline(0, color='gray', linestyle='--', linewidth=0.8, zorder=0)
    
    ax.grid(True, linestyle=':', alpha=0.6)
    ax.set_title(f'Kruznice o stredu S({stred_x}, {stred_y}) a polomeru R={polomer} {jednotka}', fontsize=14)
    ax.legend()
    
    return fig

# --- Vykresleni v aplikaci ---
fig = vykresli_kruznici_a_body(stred_x, stred_y, polomer, pocet_bodu, barva_bodu, jednotka)
st.pyplot(fig)
st.write("---")

# --- Funkce pro Vytvoreni a Stahovani PDF ---
def vytvor_pdf(stred_x, stred_y, polomer, pocet_bodu, barva_bodu, jednotka, autor_jmeno, autor_kontakt, fig):
    """Generuje PDF s grafem, parametry a udaji o autorovi (bez diakritiky)."""
    pdf = FPDF()
    pdf.add_page()
    
    # Vytvoreni docasneho PNG souboru pro FPDF 
    with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp_file:
        fig.savefig(tmp_file.name, format='png', dpi=300)
        tmp_filename = tmp_file.name 
        
    try: # <--- ZAČÁTEK BLOKU TRY
        # Nazev a Zahlavi
        pdf.set_font("Arial", "B", 16)
        pdf.cell(0, 10, "Protokol: Vykresleni bodu na kruznici", 0, 1, "C")
        pdf.set_font("Arial", "", 12)
        pdf.ln(5)

        # Udaje o Autorovi a Kontaktu
        pdf.set_fill_color(220, 220, 255) # Svetle modra
        pdf.set_font("Arial", "B", 12)
        pdf.cell(0, 8, "Informace o Autorovi", 0, 1, "L", 1)
        pdf.set_font("Arial", "", 10)
        pdf.cell(0, 6, f"Autor: {autor_jmeno}", 0, 1, "L") 
        pdf.cell(0, 6, f"Kontakt: {autor_kontakt}", 0, 1, "L")
        pdf.ln(5)

        # Vstupni Parametry
        pdf.set_font("Arial", "B", 12)
        pdf.cell(0, 8, "Vstupni Parametry Ulohy", 0, 1, "L", 1)
        pdf.set_font("Arial", "", 10)
        pdf.cell(0, 6, f"Stred: S({stred_x}, {stred_y}) {jednotka}", 0, 1, "L")
        pdf.cell(0, 6, f"Polomer: R = {polomer} {jednotka}", 0, 1, "L")
        pdf.cell(0, 6, f"Pocet bodu: {pocet_bodu}", 0, 1, "L")
        # ZDE JE OPRAVA ŘÁDKU 121
        pdf.cell(0, 6, f"Barva bodu (Hex): {barva_bodu}", 0, 1, "L")
        pdf.cell(0, 6, f"Jednotka: {jednotka}", 0, 1, "L")
        pdf.ln(10)
        
        # Vlozeni obrazku grafu 
        pdf.set_font("Arial", "B", 12)
        pdf.cell(0, 8, "Graficke Vykresleni", 0, 1, "C")
        
        # Vlozeni obrazku - zde uz chyby nenastavaji, protoze pouzivame cestu
        pdf.image(tmp_filename, x=55, y=pdf.get_y(), w=100)
        pdf.ln(110) 
        
        # Informace o pouzitych technologiich
        pdf.set_font("Arial", "B", 12)
        pdf.cell(0, 8, "Pouzite Technologie", 0, 1, "L", 1)
        pdf.set_font("Arial", "", 10)
        pdf.cell(0, 6, "Webova Aplikace: Streamlit (Python)", 0, 1, "L")
        pdf.cell(0, 6, "Vizualizace: Matplotlib (Python)", 0, 1, "L")
        pdf.cell(0, 6, "Generovani PDF: FPDF (Python)", 0, 1, "L")

        # Vraceni binarne obsahu PDF (pouzijeme puvodni latin-1)
        pdf_content = pdf.output(dest='S').encode('latin-1')
        return pdf_content
        
    finally: # <--- KONEC BLOKU TRY A ZAČÁTEK FINALLY
        # DULEZITE: Smazani docasneho souboru
        os.unlink(tmp_filename)


# --- GENERACE PDF DAT A TLACITKO PRO STAHOVANI ---

# Volani funkce a generace dat PDF
pdf_output = vytvor_pdf(stred_x, stred_y, polomer, pocet_bodu, barva_bodu, jednotka, autor_jmeno, autor_kontakt, fig)

# Tlacitko pro stazeni PDF (Melo by se objevit pod grafem)
st.download_button(
    label="Tisk do PDF s Parametry a Grafem",
    data=pdf_output,
    file_name=f"Protokol_Kruznice_R{polomer}.pdf",
    mime="application/pdf"
)

# --- Samostatne okno/sekce pro Informace o technologiich ---
with st.expander("ℹ️ Informace o Mne a Pouzitych Technologiich"):
    st.markdown(f"""
    ## Informace o Projektu
    
    Tento projekt byl vytvoren jako webova aplikace pro vizualizaci bodu na kruznici.
    
    * **Autor:** **{autor_jmeno}** (data zadana v bocnim panelu)
    * **Kontakt:** **{autor_kontakt}** (data zadana v bocnim panelu)
    
    ---
    
    ### Pouzite Technologie
    
    1.  **Streamlit:** Zvolena pro **rychly vyvoj** a vytvoreni **interaktivni webove aplikace**.
    2.  **Matplotlib:** Pouzita pro **vykresleni grafu** a presnou kontrolu nad osami, jednotkami, a zvraznenim stredu kruznice.
    3.  **NumPy:** Vyuzita pro efektivni numericke vypocty souradnic bodu.
    4.  **FPDF:** Knihovna pro **programove generovani PDF dokumentu**.
    
    ---
    
    ### Zpusob generovani PDF (Technicka poznamka)
    
    Pro obejiti omezeni FPDF, graf Matplotlib byl nejprve ulozen jako **docasny PNG soubor** na disku a pote vlozen. Docasny soubor je ihned po pouziti smazan (os.unlink).
    """)