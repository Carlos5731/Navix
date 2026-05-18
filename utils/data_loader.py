import pandas as pd
import os

BASE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")


def _limpiar_geo(df):
    df.columns = df.columns.str.strip().str.lower()
    df = df.dropna(subset=["latitud", "longitud"])
    df["latitud"] = pd.to_numeric(df["latitud"], errors="coerce")
    df["longitud"] = pd.to_numeric(df["longitud"], errors="coerce")
    df = df.dropna(subset=["latitud", "longitud"])
    # Filtro Cali (bounding box aproximado)
    df = df[
        (df["latitud"].between(3.3, 3.6)) &
        (df["longitud"].between(-76.65, -76.45))
    ]
    return df


def cargar_datos():
    # ── Estudiantes ──────────────────────────────────
    est_path = os.path.join(BASE, "estudiantes_geo.xlsx")
    estudiantes = pd.read_excel(est_path)
    estudiantes = _limpiar_geo(estudiantes)
    # Columna de nombre/label
    if "dirección" not in estudiantes.columns and "direccion" not in estudiantes.columns:
        estudiantes["label"] = "Estudiante"
    else:
        col = "dirección" if "dirección" in estudiantes.columns else "direccion"
        estudiantes["label"] = estudiantes[col]

    # ── Estaciones E21 ───────────────────────────────
    est21_path = os.path.join(BASE, "estaciones_E21.xlsx")
    estaciones = pd.read_excel(est21_path)
    estaciones = _limpiar_geo(estaciones)
    col_nombre = "estación" if "estación" in estaciones.columns else (
        "estacion" if "estacion" in estaciones.columns else estaciones.columns[0]
    )
    estaciones["label"] = estaciones[col_nombre]

    return estudiantes, estaciones
