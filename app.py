import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="¿Dónde pongo la próxima preparatoria?", layout="wide")
st.title("¿Dónde pongo la próxima preparatoria?")

UMBRAL_KM = 5
ROJO = "#E53935"
AZUL = "#1E63D6"


@st.cache_data
def cargar_datos():
    localidades = pd.read_csv("localidades_yucatan.csv")
    prepas = pd.read_csv("preparatorias_yucatan.csv")
    return localidades, prepas


localidades, prepas = cargar_datos()

lejanas = localidades[localidades["km_prepa"] > UMBRAL_KM].copy()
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
col1.metric(f"Localidades a más de {UMBRAL_KM} km", f"{len(lejanas):,}")
col2.metric("Jóvenes de 15 a 17 en ellas", f"{int(np.sum(lejanas['jovenes_15a17'])):,}")
col3.metric("Preparatorias", f"{len(prepas):,}")

st.markdown(
    f"🔴 Localidades a más de {UMBRAL_KM} km de una preparatoria &nbsp;&nbsp; "
    "🔵 Preparatorias"
)
st.map(puntos, latitude="lat", longitude="lon", color="color", size="tamano")
