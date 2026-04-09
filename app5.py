import streamlit as st
import pandas as pd
import folium
from streamlit_folium import folium_static
import io

# 1. Configuration de la page
st.set_page_config(page_title="Telecom Maps", layout="wide")

# 2. Style CSS
st.markdown("""
    <style>
    .main { background-color: #f8fafc; }
    .stButton>button { width: 100%; background-color: #1e293b; color: white; border-radius: 8px; font-weight: bold; height: 3rem; }
    .stDownloadButton>button { width: 100%; background-color: #ffffff; color: #1e293b; border: 1px solid #e2e8f0; border-radius: 8px; }
    div.stSelectbox { margin-top: -15px; }
    /* Style pour rendre les cartes plus nettes */
    .folium-map { border-radius: 10px; box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.1); }
    </style>
""", unsafe_allow_html=True)


def get_togo_map():
    """Crée une carte du Togo totalement vierge sans étiquettes"""
    m = folium.Map(
        location=[8.6195, 1.2158],
        zoom_start=7,
        tiles="CartoDB positron",
        no_labels=True
    )
    return m


def add_markers(m, df, color):
    """Ajoute des bulles encore plus petites (taille 4) sur la carte"""
    if df is None or df.empty:
        return m

    # Nettoyage des noms de colonnes (insensible à la casse/espaces)
    df.columns = [c.strip().lower() for c in df.columns]

    for _, row in df.iterrows():
        folium.CircleMarker(
            location=[row['latitude'], row['longitude']],
            radius=4,  # Taille diminuée à 4
            popup=row['nom_site'],
            color='white',
            weight=0.5,
            fill=True,
            fill_color=color,
            fill_opacity=0.9
        ).add_to(m)
    return m


def main():
    st.markdown("<h1 style='text-align: center; color: #ffbf00;'> Cartographie Telecom Togo</h1>",
                unsafe_allow_html=True)

    if 'generated' not in st.session_state:
        st.session_state.generated = False

    # --- SECTION INPUTS ---
    col1, col2, col3 = st.columns(3)
    colors = ["red", "green", "blue", "black", "orange", "purple", "gray", "cyan"]

    with col1:
        st.subheader("📍 Référentiel")
        file_all = st.file_uploader("Carte des sites", type=["xlsx"], key="u1")
        c_all = st.selectbox("Couleur", colors, index=2, key="c1")

    with col2:
        st.subheader("✅ Terminés")
        file_done = st.file_uploader("Sites réalisés", type=["xlsx"], key="u2")
        c_done = st.selectbox("Couleur", colors, index=1, key="c2")

    with col3:
        st.subheader("⏳ Restants")
        file_todo = st.file_uploader("Sites restants", type=["xlsx"], key="u3")
        c_todo = st.selectbox("Couleur", colors, index=0, key="c3")

    st.write("---")

    if st.button("🚀 LANCER LA GÉNÉRATION"):
        st.session_state.generated = True

    if st.session_state.generated:
        try:
            df_all = pd.read_excel(file_all) if file_all else None
            df_done = pd.read_excel(file_done) if file_done else None
            df_todo = pd.read_excel(file_todo) if file_todo else None

            c_left, c_right = st.columns(2)

            # Liste des configurations pour automatiser l'affichage
            map_configs = []
            if df_all is not None: map_configs.append((df_all, c_all, "Carte des sites", "globale"))
            if df_done is not None: map_configs.append((df_done, c_done, "Sites Terminés", "realises"))
            if df_todo is not None: map_configs.append((df_todo, c_todo, "Sites Restants", "restants"))

            # Affichage des cartes classiques
            for i, (df, color, title, filename) in enumerate(map_configs):
                target_col = c_left if i % 2 == 0 else c_right
                with target_col:
                    st.write(f"**{title}**")
                    m = get_togo_map()
                    add_markers(m, df, color)
                    folium_static(m, width=550)
                    # Téléchargement au format HTML (recommandé pour la qualité)
                    st.download_button("Télécharger", m._repr_html_(), f"{filename}.html", key=f"dl_{i}")

            # 4. Carte Bilan
            if df_done is not None and df_todo is not None:
                with c_right if len(map_configs) % 2 != 0 else c_left:
                    st.write("**Carte Bilan**")
                    m4 = get_togo_map()
                    add_markers(m4, df_done, c_done)
                    add_markers(m4, df_todo, c_todo)
                    folium_static(m4, width=550)
                    st.download_button("Télécharger", m4._repr_html_(), "carte_bilan.html", key="dl_bilan")

        except Exception as e:
            st.error(f"Erreur : {e}")


if __name__ == "__main__":
    main()