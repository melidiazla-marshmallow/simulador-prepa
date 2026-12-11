import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="¿Dónde pongo la próxima preparatoria?", layout="wide")
st.title("¿Dónde pongo la próxima preparatoria?")

ROJO = "#E53935"
AZUL = "#1E63D6"


@st.cache_data
def cargar_datos():
    localidades = pd.read_csv("localidades_yucatan.csv")
    prepas = pd.read_csv("preparatorias_yucatan.csv")
    return localidades, prepas


localidades, prepas = cargar_datos()

umbral_km = st.slider(
    "Una prepa queda lejos a partir de (km)", min_value=1, max_value=20, value=5
)

lejanas = localidades[localidades["km_prepa"] > umbral_km].copy()
lejanas["color"] = ROJO
lejanas["tamano"] = 300

prepas_mapa = prepas[["lat", "lon"]].copy()
prepas_mapa["color"] = AZUL
prepas_mapa["tamano"] = 300

puntos = pd.concat(
    [lejanas[["lat", "lon", "color", "tamano"]], prepas_mapa],
    ignore_index=True,
)

col1, col2, col3 = st.columns(3)
col1.metric(
    f"Jóvenes de 15 a 17 años a más de {umbral_km} km",
    f"{int(np.sum(lejanas['jovenes_15a17'])):,}",
)
col2.metric(f"Localidades a más de {umbral_km} km", f"{len(lejanas):,}")
col3.metric("Preparatorias", f"{len(prepas):,}")

st.markdown(
    f"🔴 Localidades a más de {umbral_km} km de una preparatoria &nbsp;&nbsp; "
    "🔵 Preparatorias"
)
st.map(puntos, latitude="lat", longitude="lon", color="color", size="tamano")
