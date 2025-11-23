import streamlit as st
import pandas as pd

# --- KONFIGURACJA STRONY ---
st.set_page_config(page_title="Smak Kielbasy Calculator", page_icon="🥩", layout="centered")

# --- BAZA DANYCH PRZEPISÓW (Twoja wiedza) ---
RECIPES = {
    "Hungarian Sausage": {
        "meat_ratios": {
            "Ham (Szynka)": 40.0,
            "Collar (Karczek)": 20.8,
            "Belly (Boczek)": 24.0,
            "Fat (Tłuszcz)": 5.5
        },
        "water_percent": 7.0,
        "spices_per_kg_total": { # Gramy na kg masy
            "Sól/Peklosól": 16.5,
            "Papryka": 7.0,
            "HUSA Combi": 8.0,
            "Czosnek": 4.0
        }
    },
    "Traditional Sausage": {
        "meat_ratios": {
            "Ham (Szynka)": 60.0,
            "Collar (Karczek)": 0.0, # Nie używa
            "Belly (Boczek)": 0.0,   # Nie używa
            "Fat (Tłuszcz)": 20.0
        },
        "water_percent": 10.0,
        "spices_per_kg_total": {
            "Sól/Peklosól": 18.0,
            "Czosnek": 5.0,
            "Pieprz": 3.0,
            "Majeranek": 2.0
        }
    }
}

# --- NAGŁÓWEK ---
st.title("🥩 Smak Kielbasy")
st.subheader("Kalkulator Produkcji / Production Calculator")
st.markdown("---")

# --- WYBÓR KIEŁBASY ---
selected_recipe_name = st.selectbox("Wybierz produkt / Select Product:", list(RECIPES.keys()))
recipe = RECIPES[selected_recipe_name]

st.info(f"Wybrano: **{selected_recipe_name}**")

# --- SEKCJA 1: CO MAMY W LODÓWCE? (INPUT) ---
st.markdown("### 1. Co masz w lodówce? (Fridge leftovers)")
col1, col2 = st.columns(2)

with col1:
    ham_input = st.number_input("Ham (Szynka) [kg]", min_value=0.0, step=0.1, format="%.2f")
    belly_input = st.number_input("Belly (Boczek) [kg]", min_value=0.0, step=0.1, format="%.2f")

with col2:
    # Zakładamy, że Collar i Fat są w zamrażarce, ale może ktoś ma resztkę?
    # Dla uproszczenia tutaj dajemy opcję wpisania, jeśli 0 to system dobierze.
    st.write("Czy masz resztki Karczku/Tłuszczu?")
    collar_residue = st.number_input("Resztka Collar (Karczek) [kg]", min_value=0.0, step=0.1)
    fat_residue = st.number_input("Resztka Fat (Tłuszcz) [kg]", min_value=0.0, step=0.1)

# --- LOGIKA OBLICZEŃ ---
if st.button("PRZELICZ PRODUKCJĘ (CALCULATE)", type="primary"):
    
    ratios = recipe["meat_ratios"]
    
    # 1. Obliczamy maksymalną możliwą produkcję dla każdego składnika, który wpisano
    limits = []
    
    # Dla Szynki
    if ham_input > 0 and ratios["Ham (Szynka)"] > 0:
        limits.append(ham_input / (ratios["Ham (Szynka)"] / 100))
    elif ham_input == 0 and ratios["Ham (Szynka)"] > 0:
        st.error("Błąd: Ten przepis wymaga Szynki! Wpisz ilość.")
        st.stop()
        
    # Dla Boczku (jeśli przepis go wymaga)
    if ratios["Belly (Boczek)"] > 0:
        if belly_input > 0:
            limits.append(belly_input / (ratios["Belly (Boczek)"] / 100))
        else:
            # Jeśli przepis chce boczku, a wpisaliśmy 0, to system zakłada że dobieramy.
            pass 

    # Wybieramy "Wąskie Gardło" - najmniejszą możliwą produkcję
    if not limits:
        total_batch_meat = 0
    else:
        total_batch_meat = min(limits)

    if total_batch_meat > 0:
        st.success(f"✅ Maksymalna partia (Total Batch): {total_batch_meat:.2f} kg")
        st.markdown("---")

        # --- SEKCJA 2: WYNIKI (INSTRUKCJA) ---
        st.markdown("### 2. Instrukcja dla pracownika (Action Plan)")
        
        # Obliczamy ile czego potrzeba
        needed_ham = total_batch_meat * (ratios["Ham (Szynka)"] / 100)
        needed_collar = total_batch_meat * (ratios["Collar (Karczek)"] / 100)
        needed_belly = total_batch_meat * (ratios["Belly (Boczek)"] / 100)
        needed_fat = total_batch_meat * (ratios["Fat (Tłuszcz)"] / 100)
        
        # Obliczamy bilans (Ile wziąć z lodówki, ile dobrać)
        
        # Kolumny do wyświetlania
        col_res, col_act = st.columns(2)
        
        with col_res:
            st.markdown("#### 🧊 Z LODÓWKI (Fridge)")
            st.write(f"**Szynka:** {min(ham_input, needed_ham):.2f} kg")
            if ham_input > needed_ham:
                st.warning(f"(Zostanie ci: {ham_input - needed_ham:.2f} kg)")
            
            if ratios["Belly (Boczek)"] > 0:
                st.write(f"**Boczek:** {min(belly_input, needed_belly):.2f} kg")
                if belly_input > needed_belly:
                    st.warning(f"(Zostanie ci: {belly_input - needed_belly:.2f} kg)")
        
        with col_act:
            st.markdown("#### ❄️ DOBIERZ (Freezer)")
            
            # Collar
            to_add_collar = max(0, needed_collar - collar_residue)
            if to_add_collar > 0:
                st.metric("Collar (Karczek)", f"{to_add_collar:.2f} kg")
            else:
                st.write("Collar: Wystarczy resztka.")

            # Fat
            to_add_fat = max(0, needed_fat - fat_residue)
            if to_add_fat > 0:
                st.metric("Cutting Fat", f"{to_add_fat:.2f} kg")
            else:
                st.write("Fat: Wystarczy resztka.")
                
            # Belly (Jeśli zabrakło w lodówce)
            to_add_belly = max(0, needed_belly - belly_input)
            if to_add_belly > 0:
                st.metric("Belly (Boczek)", f"{to_add_belly:.2f} kg", delta="Brakło w lodówce")

        st.markdown("---")
        
        # --- SEKCJA 3: DODATKI ---
        st.markdown("### 3. Woda i Przyprawy")
        water_amount = total_batch_meat * (recipe["water_percent"] / 100)
        st.info(f"💧 **Woda/Lód do dodania:** {water_amount:.2f} kg (Litrów)")
        
        with st.expander("Kliknij, aby zobaczyć dokładne wagi przypraw"):
            spices_data = []
            for spice, amount in recipe["spices_per_kg_total"].items():
                total_spice = total_batch_meat * amount
                spices_data.append([spice, f"{total_spice:.1f} g"])
            
            df_spices = pd.DataFrame(spices_data, columns=["Przyprawa", "Ilość"])
            st.table(df_spices)

    else:
        st.warning("Wpisz wagę szynki lub boczku, aby obliczyć partię.")
