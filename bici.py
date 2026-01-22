import streamlit as st
import datetime
import pandas as pd
import os

# --- CONFIGURAZIONE PAGINA ---
st.set_page_config(page_title="Valutatore Granbike", layout="centered")

# --- CSS STILE (CORNICE + GRAFICA) ---
st.markdown("""
    <style>
    /* CORNICE BICOLORE NERA E ROSSA */
    [data-testid="stAppViewContainer"] {
        border: 10px solid;
        border-image: linear-gradient(135deg, black 50%, #D32F2F 50%) 1;
        padding: 10px;
    }

    .big-font { font-size:24px !important; font-weight: bold; color: #333; }
    
    .result-box {
        background-color: #e8f5e9;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #2e7d32;
        margin-top: 20px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    
    .main-price {
        font-size: 50px;
        font-weight: bold;
        color: #1b5e20;
    }
    
    .cost-item {
        color: #c62828;
        font-weight: bold;
    }
    
    /* Titolo centrato */
    h1 {
        text-align: center;
    }
    </style>
    """, unsafe_allow_html=True)

# --- CARICAMENTO LOGO ---
# Cerca il file logo.png nella stessa cartella
try:
    st.image("logo.png", use_container_width=True) # Se hai una versione vecchia di streamlit usa use_column_width=True
except:
    # Se non trova il logo, non si rompe ma mostra solo il titolo
    pass

st.title("Valutatore usato by Granbike")
st.markdown("<p style='text-align: center;'>Sistema di valutazione professionale certificato</p>", unsafe_allow_html=True)

# --- FUNZIONI UTILI ---
def get_current_model_year():
    today = datetime.date.today()
    if today.month > 9 or (today.month == 9 and today.day >= 30):
        return today.year + 1
    else:
        return today.year

def calcola_svalutazione_annuale(prezzo_nuovo_lordo, anno_bici):
    current_my = get_current_model_year()
    prezzo_netto_nuovo = prezzo_nuovo_lordo / 1.22
    valore_attuale = prezzo_netto_nuovo
    
    storico_calcoli = []
    anni_da_calcolare = list(range(anno_bici, current_my + 1))
    counter_anni = 1 
    
    for anno in anni_da_calcolare:
        perc = 0
        if counter_anni == 1: perc = 0.20
        elif counter_anni == 2: perc = 0.18
        elif counter_anni == 3: perc = 0.14
        elif counter_anni == 4: perc = 0.11
        else: perc = 0.10
            
        perdita = valore_attuale * perc
        valore_precedente = valore_attuale
        valore_attuale = valore_attuale - perdita
        
        storico_calcoli.append({
            "Anno": anno,
            "Età": f"{counter_anni}° Anno",
            "Valore Iniziale": f"€ {valore_precedente:,.0f}",
            "Svalutazione": f"-{int(perc*100)}%",
            "Valore Finale": f"€ {valore_attuale:,.0f}"
        })
        counter_anni += 1
            
    return prezzo_netto_nuovo, valore_attuale, storico_calcoli

# --- INTERFACCIA UTENTE ---

# 1. DATI PRINCIPALI
st.subheader("1. Dati Bicicletta")
c1, c2 = st.columns(2)
with c1:
    marchio = st.text_input("Marchio", placeholder="Es. Cube").strip()
    modello = st.text_input("Modello", placeholder="Es. Agree C:62")
with c2:
    valore_nuovo = st.number_input("Valore al Nuovo (€ iva inc.)", min_value=0, step=100, value=4500)
    anno_corr = get_current_model_year()
    lista_anni = list(range(anno_corr, 2005, -1))
    idx_2023 = lista_anni.index(2023) if 2023 in lista_anni else 0
    anno_prod = st.selectbox("Anno Produzione (Model Year)", lista_anni, index=idx_2023)

st.markdown("---")

# 2. STATO D'USO E RIPRISTINI
st.subheader("2. Stato d'uso e Ripristini")
col_sx, col_dx = st.columns(2)

costi_fissi = 0
log_detrazioni = [] 

with col_sx:
    st.markdown("**Condizioni Generali**")
    check_estetica = st.checkbox("Condizione estetica non ottimale (-10%)")
    
    st.markdown("**Manutenzione Trasmissione**")
    check_catena = st.checkbox("Sostituzione Catena (-50€)")
    check_corone = st.checkbox("Sostituzione Corone (-100€)")
    check_cassetta = st.checkbox("Sostituzione Cassetta (-60€)")

with col_dx:
    st.markdown("**Componentistica & Altro**")
    check_pastiglie = st.checkbox("Sostituzione Pastiglie (-20€)")
    check_nastro = st.checkbox("Sostituzione Nastro Manubrio (-25€)")
    check_tagliando = st.checkbox("Tagliando Generale (-25€)")

st.markdown("---")

# 3. INPUT NUMERICI
c_ruote, c_motore, c_altro = st.columns(3)

with c_ruote:
    num_copertoni = st.number_input("N° Copertoni da sostituire", min_value=0, max_value=2, step=1)
    st.caption("60€ a copertone")

with c_motore:
    km_ebike = st.number_input("Chilometraggio (solo E-bike)", min_value=0, step=100)
    st.caption("Svalutazione extra se > 2000km")

with c_altro:
    altro_valore = st.number_input("Altro (Danni/Lavori extra)", min_value=0.0, step=10.0)
    st.caption("Importo in Euro da sottrarre")

# --- LOGICA DI CALCOLO FINALE ---
if st.button("CALCOLA VALORE DI RITIRO", type="primary"):
    if valore_nuovo > 0:
        # A. Calcolo base annuale
        netto_nuovo, valore_base, storico = calcola_svalutazione_annuale(valore_nuovo, anno_prod)
        valore_corrente = valore_base
        
        # B. Fattore Marchio
        top_brands = ["cube", "bmc", "scott", "gusoline"]
        marchio_utente = marchio.lower() if marchio else ""
        
        is_top_brand = False
        if marchio_utente in top_brands:
            is_top_brand = True
        
        malus_marchio = 0
        if not is_top_brand and marchio_utente != "":
            malus_marchio = valore_corrente * 0.05
            valore_corrente -= malus_marchio
            log_detrazioni.append(f"Brand non Premium (-5%): -€ {malus_marchio:.2f}")

        # C. Condizione Estetica
        if check_estetica:
            malus_estetica = valore_corrente * 0.10
            valore_corrente -= malus_estetica
            log_detrazioni.append(f"Estetica non ottimale (-10%): -€ {malus_estetica:.2f}")

        # D. Chilometraggio E-Bike
        if km_ebike >= 2000:
            perc_km = 0
            if km_ebike <= 4000:
                perc_km = 0.02 
                desc_km = "Km E-bike (2k-4k)"
            else:
                perc_km = 0.06 
                desc_km = "Km E-bike (>4k)"
            
            malus_km = valore_corrente * perc_km
            valore_corrente -= malus_km
            log_detrazioni.append(f"{desc_km}: -€ {malus_km:.2f}")

        # E. Costi Fissi
        if check_catena:
            valore_corrente -= 50
            log_detrazioni.append("Sost. Catena: -€ 50.00")
        if check_corone:
            valore_corrente -= 100
            log_detrazioni.append("Sost. Corone: -€ 100.00")
        if check_cassetta:
            valore_corrente -= 60
            log_detrazioni.append("Sost. Cassetta: -€ 60.00")
        if check_pastiglie:
            valore_corrente -= 20
            log_detrazioni.append("Sost. Pastiglie: -€ 20.00")
        if check_nastro:
            valore_corrente -= 25
            log_detrazioni.append("Sost. Nastro: -€ 25.00")
        if check_tagliando:
            valore_corrente -= 25
            log_detrazioni.append("Tagliando Generale: -€ 25.00")
        
        # Copertoni
        if num_copertoni > 0:
            costo_gomme = num_copertoni * 60
            valore_corrente -= costo_gomme
            log_detrazioni.append(f"Sost. {num_copertoni} Copertoni: -€ {costo_gomme:.2f}")

        # Altro
        if altro_valore > 0:
            valore_corrente -= altro_valore
            log_detrazioni.append(f"Altro/Extra: -€ {altro_valore:.2f}")

        # --- OUTPUT VISIVO ---
        
        st.markdown(f"""
        <div class="result-box">
            <p style="font-size: 18px; margin-bottom: 0;">VALORE FINALE OFFERTO:</p>
            <p class="main-price">€ {valore_corrente:,.2f}</p>
            <p style="font-size: 14px;"><i>(Calcolato partendo da un valore residuo base di € {valore_base:,.2f})</i></p>
        </div>
        """, unsafe_allow_html=True)
        
        if log_detrazioni:
            st.subheader("📉 Dettaglio Detrazioni Applicate")
            for voce in log_detrazioni:
                st.markdown(f"- <span class='cost-item'>{voce}</span>", unsafe_allow_html=True)
        
        with st.expander("Vedi calcolo svalutazione annuale (Base)"):
            st.write("Tabella di deprezzamento standard (prima dei ripristini):")
            st.table(pd.DataFrame(storico))

    else:
        st.error("Inserisci un valore al nuovo maggiore di 0.")