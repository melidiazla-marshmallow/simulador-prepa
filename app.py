import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="¿Dónde pongo la próxima preparatoria?", layout="wide")
st.title("¿Dónde pongo la próxima preparatoria?")

ROJO = "#E53935"
AZUL = "#1E63D6"
VERDE = "#2E9E44"
AMARILLO = "#F5C400"
RADIO_TIERRA_KM = 6371.0
MIN_HABITANTES = 200


@st.cache_data
def cargar_datos():
    localidades = pd.read_csv("localidades_yucatan.csv")
    prepas = pd.read_csv("preparatorias_yucatan.csv")
    return localidades, prepas


def haversine_km(lat1, lon1, lat2, lon2):
    """Distancia en línea recta sobre la Tierra, en km."""
    lat1, lon1, lat2, lon2 = map(np.radians, (lat1, lon1, lat2, lon2))
    a = (
        np.sin((lat2 - lat1) / 2) ** 2
        + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    )
    return 2 * RADIO_TIERRA_KM * np.arcsin(np.sqrt(a))


localidades, prepas = cargar_datos()

umbral_km = st.slider(
    "Una prepa queda lejos a partir de (km)", min_value=1, max_value=20, value=5
)

candidatas = localidades[localidades["poblacion"] >= MIN_HABITANTES].copy()
candidatas["etiqueta"] = candidatas["localidad"] + ", " + candidatas["municipio"]
candidatas = candidatas.sort_values("etiqueta")

eleccion = st.selectbox(
    f"¿Dónde pongo la prepa nueva? (localidades de {MIN_HABITANTES} habitantes o más)",
    candidatas["etiqueta"],
    index=None,
    placeholder="Elige una localidad",
)

# Distancia de cada localidad a la prepa más cercana, con y sin la prepa nueva
km_hoy = localidades["km_prepa"].to_numpy()
if eleccion is None:
    nueva = None
    km_nuevo = km_hoy
else:
    nueva = candidatas.loc[candidatas["etiqueta"] == eleccion].iloc[0]
    km_a_nueva = haversine_km(
        localidades["lat"].to_numpy(), localidades["lon"].to_numpy(),
        nueva["lat"], nueva["lon"],
    )
    km_nuevo = np.minimum(km_hoy, km_a_nueva)

lejos_hoy = km_hoy > umbral_km
lejos_nuevo = km_nuevo > umbral_km
acercadas = lejos_hoy & ~lejos_nuevo

jovenes = localidades["jovenes_15a17"].to_numpy()
jovenes_hoy = int(jovenes[lejos_hoy].sum())
jovenes_nuevo = int(jovenes[lejos_nuevo].sum())

col1, col2, col3 = st.columns(3)
col1.metric(f"Jóvenes de 15 a 17 años lejos hoy (> {umbral_km} km)", f"{jovenes_hoy:,}")
col2.metric("Jóvenes lejos con la prepa nueva", f"{jovenes_nuevo:,}")
col3.metric("Jóvenes que acercaste", f"{jovenes_hoy - jovenes_nuevo:,}")

# Puntos del mapa: rojo = siguen lejos, verde = acercadas, azul = prepas, amarillo = nueva
capas = [
    localidades.loc[lejos_nuevo, ["lat", "lon"]].assign(color=ROJO, tamano=300),
    localidades.loc[acercadas, ["lat", "lon"]].assign(color=VERDE, tamano=400),
    prepas[["lat", "lon"]].assign(color=AZUL, tamano=300),
]
if nueva is not None:
    capas.append(
        pd.DataFrame({"lat": [nueva["lat"]], "lon": [nueva["lon"]],
                      "color": [AMARILLO], "tamano": [900]})
    )
puntos = pd.concat(capas, ignore_index=True)

leyenda = [
    f"🔴 Localidades a más de {umbral_km} km de una prepa",
    "🔵 Preparatorias actuales",
]
if nueva is not None:
    leyenda += ["🟢 Localidades que acercaste", f"🟡 Prepa nueva en {eleccion}"]
st.caption(" &nbsp;·&nbsp; ".join(leyenda))

st.map(puntos, latitude="lat", longitude="lon", color="color", size="tamano")
