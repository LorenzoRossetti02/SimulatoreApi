import streamlit as st
import pandas as pd
import math

# --- CONFIGURAZIONE ---
st.set_page_config(page_title="Simulatore Apicoltura Pro", layout="wide", page_icon="🐝")

# --- INIZIALIZZAZIONE DATI (SESSION STATE) ---
if 'df_variabili' not in st.session_state:
    st.session_state.df_variabili = pd.DataFrame([
        {"Voce": "Cera e Telaini", "Prezzo Unitario (€)": 2.50, "Quantità": 2, "Note": "Per arnia"},
        {"Voce": "Nutrizione (Sciroppo)", "Prezzo Unitario (€)": 1.50, "Quantità": 12, "Note": "Kg per arnia"},
        {"Voce": "Trattamento Varroa", "Prezzo Unitario (€)": 6.00, "Quantità": 1, "Note": "Invernale/Estivo"},
    ])

if 'df_investimenti' not in st.session_state:
    st.session_state.df_investimenti = pd.DataFrame([
        {"Bene Strumentale": "Acquisto Arnia Completa", "Costo Totale (€)": 70.00, "Quantità": 1, "Anni Ammortamento": 10},
        {"Bene Strumentale": "Smielatore/Lab", "Costo Totale (€)": 2000.00, "Quantità": 1, "Anni Ammortamento": 15},
        {"Bene Strumentale": "Furgone/Mezzi", "Costo Totale (€)": 10000.00, "Quantità": 1, "Anni Ammortamento": 8},
    ])

if 'df_fissi' not in st.session_state:
    st.session_state.df_fissi = pd.DataFrame([
        {"Voce Spesa": "Commercialista", "Costo Annuo (€)": 1000.00},
        {"Voce Spesa": "Contributi INPS", "Costo Annuo (€)": 4200.00},
        {"Voce Spesa": "Assicurazione", "Costo Annuo (€)": 450.00},
    ])

# --- SIDEBAR: I PARAMETRI CHE FANNO LA DIFFERENZA ---
with st.sidebar:
    st.title("🎛️ Pannello di Controllo")
    
    st.subheader("1. Produzione e Vendita")
    num_arnie = st.number_input("Numero Arnie in produzione", value=80, step=5)
    kg_miele = st.number_input("Kg Miele per Arnia", value=15.0)
    prezzo_miele = st.number_input("Prezzo Vendita (€/kg)", value=14.0)
    
    st.divider()
    
    st.subheader("2. Parametri Lavoro")
    st.info("Questi dati servono a calcolare se l'azienda è efficiente o se ti stai 'sottopagando'.")
    ore_lavoro_arnia = st.number_input("Ore lavoro per arnia (anno)", value=10.0, help="Quanto tempo dedichi in totale a una singola cassa in un anno?")
    costo_orario_desiderato = st.number_input("Valore della tua ora (€)", value=15.0, help="Quanto pagheresti un operaio bravo per fare il tuo lavoro?")
    
    st.divider()
    
    st.subheader("3. Obiettivo Finale")
    stipendio_target_mese = st.number_input("Quanto vuoi in tasca a fine mese? (€)", value=2000.0)

# --- FUNZIONI DI CALCOLO ---
def calcola_totale_variabili(df):
    totale = 0
    for index, row in df.iterrows():
        totale += row["Prezzo Unitario (€)"] * row["Quantità"]
    return totale

def calcola_ammortamenti(df, n_arnie):
    quota_arnie_singola = 0 
    quota_aziendale_totale = 0
    for index, row in df.iterrows():
        if row["Anni Ammortamento"] > 0:
            quota_annua = (row["Costo Totale (€)"] * row["Quantità"]) / row["Anni Ammortamento"]
            # Logica semplificata: se il costo totale è basso (<200€) lo consideriamo "per arnia" (es. arnia stessa)
            # Se è alto (es. furgone) lo consideriamo "costo aziendale"
            if row["Costo Totale (€)"] < 200: 
                quota_arnie_singola += quota_annua
            else:
                quota_aziendale_totale += quota_annua
    return quota_arnie_singola, quota_aziendale_totale

def calcola_fissi(df):
    return df["Costo Annuo (€)"].sum()

# --- CALCOLO CORE ---
# 1. Costi Variabili
costo_variabile_unitario = calcola_totale_variabili(st.session_state.df_variabili)
costi_variabili_totali = costo_variabile_unitario * num_arnie

# 2. Ammortamenti
ammort_unitario, ammort_aziendale = calcola_ammortamenti(st.session_state.df_investimenti, num_arnie)
ammortamento_totale = (ammort_unitario * num_arnie) + ammort_aziendale

# 3. Costi Fissi
costi_fissi_totali = calcola_fissi(st.session_state.df_fissi)

# 4. Totale Costi Uscita (Senza Lavoro)
totale_spese_vive = costi_variabili_totali + ammortamento_totale + costi_fissi_totali

# 5. Ricavi
fatturato_totale = num_arnie * kg_miele * prezzo_miele

# 6. Margini e Lavoro
utile_lordo_operativo = fatturato_totale - totale_spese_vive # Soldi rimasti in banca
ore_totali_lavorate = num_arnie * ore_lavoro_arnia
valore_lavoro_manuale = ore_totali_lavorate * costo_orario_desiderato # Il tuo "stipendio virtuale"

tornaconto_imprenditoriale = utile_lordo_operativo - valore_lavoro_manuale # Il vero profitto aziendale

# --- INTERFACCIA ---
st.title("🐝 Apicoltura Manager Pro")

tab1, tab2, tab3 = st.tabs(["📝 1. Dettaglio Costi", "📊 2. Analisi Bilancio", "🚀 3. SIMULATORE OBIETTIVI"])

with tab1:
    col1, col2 = st.columns(2)
    with col1:
        st.write("**A. Spese Variabili (Consumo annuo per arnia)**")
        edited_variabili = st.data_editor(st.session_state.df_variabili, num_rows="dynamic", key="editor_var")
        st.caption(f"Totale variabile per arnia: € {costo_variabile_unitario:.2f}")

    with col2:
        st.write("**B. Investimenti & Ammortamenti**")
        edited_investimenti = st.data_editor(st.session_state.df_investimenti, num_rows="dynamic", key="editor_inv")
    
    st.write("**C. Spese Fisse di Struttura**")
    edited_fissi = st.data_editor(st.session_state.df_fissi, num_rows="dynamic", key="editor_fix")

    # Aggiorna lo stato se modificato (Streamlit lo fa in automatico col key, ma forziamo il ricalcolo al prossimo ciclo)

with tab2:
    st.header("Analisi Economica Attuale")
    
    # KPI Principali
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Fatturato", f"€ {fatturato_totale:,.2f}")
    c2.metric("Spese Totali (Vive)", f"€ {totale_spese_vive:,.2f}", delta="- Uscite", delta_color="inverse")
    c3.metric("Utile Lordo (Cassa)", f"€ {utile_lordo_operativo:,.2f}", help="Soldi che restano sul conto corrente")
    c4.metric("Costo Produzione Miele", f"€ {(totale_spese_vive / (num_arnie * kg_miele)):.2f} / Kg", help="Quanto ti costa produrre 1kg di miele")

    st.divider()
    
    # SEZIONE CRUCIALE: LAVORO vs IMPRESA
    st.subheader("🛠️ Efficienza: Lavoro Manuale vs Tornaconto")
    
    col_lav1, col_lav2, col_lav3 = st.columns(3)
    
    with col_lav1:
        st.info("👷‍♂️ 1. Il tuo Stipendio 'Manuale'")
        st.write(f"Ore lavorate: **{ore_totali_lavorate:,.0f}**")
        st.write(f"Pagate a: **€ {costo_orario_desiderato} /ora**")
        st.metric("Compenso Lavoro", f"€ {valore_lavoro_manuale:,.2f}")
    
    with col_lav2:
        if tornaconto_imprenditoriale > 0:
            st.success("🎩 2. Tornaconto d'Impresa (Profitto)")
            st.write("L'azienda genera ricchezza oltre al tuo stipendio.")
            st.metric("Extra Profitto", f"€ {tornaconto_imprenditoriale:,.2f}")
        else:
            st.error("⚠️ 2. Tornaconto d'Impresa (Perdita)")
            st.write("L'azienda non copre completamente il costo del tuo lavoro.")
            st.metric("Perdita Teorica", f"€ {tornaconto_imprenditoriale:,.2f}")

    with col_lav3:
        st.warning("💰 3. Totale Reale in Tasca")
        st.write("Somma di Stipendio + Utile")
        totale_reale_mese = utile_lordo_operativo / 12
        st.metric("Totale Annuo", f"€ {utile_lordo_operativo:,.2f}")
        st.metric("Mensile Netto", f"€ {totale_reale_mese:,.2f}")

with tab3:
    st.header(f"🎯 Simulatore: Obiettivo € {stipendio_target_mese:,.0f} / mese")
    st.markdown("Qui calcoliamo quante arnie servono per raggiungere il tuo obiettivo di reddito TOTALE (Lavoro + Utile).")
    
    stipendio_annuo_target = stipendio_target_mese * 12
    
    # Margine di contribuzione per arnia (Ricavo - Costi Variabili - Ammortamento Arnia)
    # Nota: I costi fissi aziendali non cambiano (quasi) all'aumentare delle arnie, quindi li sottraiamo dal totale
    
    margine_unitario_arnia = (kg_miele * prezzo_miele) - costo_variabile_unitario - ammort_unitario
    
    if margine_unitario_arnia > 0:
        # Formula: (Target + Costi Fissi Totali) / Margine per arnia
        arnie_necessarie = (stipendio_annuo_target + costi_fissi_totali + ammort_aziendale) / margine_unitario_arnia
        arnie_necessarie = math.ceil(arnie_necessarie)
        
        col_sim1, col_sim2 = st.columns([1,2])
        
        with col_sim1:
            delta_arnie = arnie_necessarie - num_arnie
            st.metric("Arnie Necessarie", f"{arnie_necessarie}", delta=f"{delta_arnie} da aggiungere")
        
        with col_sim2:
            st.write(f"Con i costi attuali, per portarti a casa **€ {stipendio_target_mese}** netti al mese:")
            ore_necessarie = arnie_necessarie * ore_lavoro_arnia
            st.info(f"Serve gestire **{arnie_necessarie}** alveari.")
            
            if ore_necessarie > 1600:
                st.error(f"⚠️ ATTENZIONE: Questo richiederebbe **{ore_necessarie:,.0f} ore/anno**. È quasi impossibile da solo (un full time è circa 1700h).")
                st.write("Consiglio: Devi alzare il prezzo del miele, ridurre i costi o assumere qualcuno.")
            else:
                st.success(f"Impegno lavorativo stimato: **{ore_necessarie:,.0f} ore/anno** (Gestibile).")
                
    else:
        st.error("❌ ERRORE CRITICO: Il margine per arnia è negativo o troppo basso. Anche con 1000 arnie non raggiungeresti l'obiettivo perché perdi soldi su ogni cassa.")