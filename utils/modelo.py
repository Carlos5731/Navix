"""
Modelo Predictivo de Movilidad – UNIAJC
========================================
Integra las celdas del notebook de Colab en funciones reutilizables:
  - calcular_ruta_optima(): encuentra la estación más cercana y estima tiempo
  - obtener_clima_simulado(): simula impacto climático (sin API key real)
"""

import math
import random
import pandas as pd
import os
import numpy as np

BASE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")

# ── Tiempos base entre estaciones (minutos) ──────────────────────────────────
# Basado en la ruta E21 real (Menga → Capri).
# Índice = posición en la ruta (0 = Menga, 16 = Capri)
TIEMPOS_BASE_INTER = [2.5, 2.0, 2.0, 2.5, 1.5, 2.0, 1.5, 1.5, 1.5, 2.0,
                       2.5, 2.5, 2.0, 2.5, 2.5, 2.0]  # 16 segmentos
DESVIACION_STD = 0.8  # minutos (varianza del modelo)


# ── Factores del modelo (Celda 5 y 6 del notebook) ───────────────────────────
FACTOR_HORA_PICO = 0.20      # +20 % en hora pico
FACTOR_DIA_ALTO  = 0.15      # +15 % Lunes/Miércoles/Viernes
DIAS_ALTO_TRAFICO = {"Lunes", "Miércoles", "Viernes"}
HORAS_PICO = [(6, 9), (17, 19)]

# ── Datos de estaciones ───────────────────────────────────────────────────────
_estaciones_cache = None

def _cargar_estaciones():
    global _estaciones_cache
    if _estaciones_cache is None:
        df = pd.read_excel(os.path.join(BASE, "estaciones_E21.xlsx"))
        df.columns = df.columns.str.strip().str.lower()
        col_nombre = "estación" if "estación" in df.columns else (
            "estacion" if "estacion" in df.columns else df.columns[0]
        )
        df["nombre"] = df[col_nombre]
        _estaciones_cache = df[["nombre", "latitud", "longitud"]].dropna()
    return _estaciones_cache


# ── Utilidades geométricas ────────────────────────────────────────────────────
def _distancia_m(lat1, lon1, lat2, lon2):
    """Fórmula de Haversine → metros."""
    R = 6_371_000
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlam = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlam / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))


def _es_hora_pico(hora: int) -> bool:
    return any(h0 <= hora <= h1 for h0, h1 in HORAS_PICO)


# ── Modelo principal (Celdas 4–8 del notebook) ───────────────────────────────
def calcular_ruta_optima(lat_estudiante: float, lon_estudiante: float,
                          hora: int, dia: str) -> dict:
    """
    Dado un punto de origen (lat/lon) del estudiante, hora y día de semana,
    retorna:
      - estación más cercana
      - distancia a pie (m)
      - tiempo caminando (min)
      - tiempo en bus hasta la UNIAJC (Estación Torre de Cali / San Pedro)
      - factores aplicados
      - grafo simplificado de la ruta
    """
    estaciones = _cargar_estaciones()

    # 1. Estación más cercana ──────────────────────────────────────────────────
    distancias = []
    for _, est in estaciones.iterrows():
        d = _distancia_m(lat_estudiante, lon_estudiante,
                         est["latitud"], est["longitud"])
        distancias.append({"nombre": est["nombre"], "distancia": d,
                           "lat": est["latitud"], "lon": est["longitud"]})

    distancias.sort(key=lambda x: x["distancia"])
    mas_cercana = distancias[0]

    # Índice de la estación más cercana en la ruta
    idx_inicio = estaciones.index[
        estaciones["nombre"] == mas_cercana["nombre"]
    ].tolist()
    idx_inicio = idx_inicio[0] if idx_inicio else 0

    # UNIAJC → estación Torre de Cali (índice 6) o San Pedro (7)
    IDX_UNIAJC = 6  # Torre de Cali es la más cercana a la UNIAJC

    # 2. Tiempo caminando a la estación ───────────────────────────────────────
    VEL_CAMINATA = 83  # m/min (~5 km/h)
    tiempo_caminata = mas_cercana["distancia"] / VEL_CAMINATA

    # 3. Tiempo en bus (suma segmentos de la ruta) ────────────────────────────
    i_start = min(idx_inicio, IDX_UNIAJC)
    i_end   = max(idx_inicio, IDX_UNIAJC)
    tiempo_bus_base = sum(TIEMPOS_BASE_INTER[i_start:i_end]) if i_start < i_end else 0

    # 4. Factores del modelo ───────────────────────────────────────────────────
    f_hora = FACTOR_HORA_PICO if _es_hora_pico(hora) else 0
    f_dia  = FACTOR_DIA_ALTO  if dia in DIAS_ALTO_TRAFICO else 0

    tiempo_bus_ajustado = tiempo_bus_base * (1 + f_hora + f_dia)

    # 5. Variabilidad estadística (Celda 6) ───────────────────────────────────
    tiempo_bus_final = float(np.random.normal(tiempo_bus_ajustado, DESVIACION_STD))
    tiempo_bus_final = max(tiempo_bus_final, 0)

    tiempo_total = tiempo_caminata + tiempo_bus_final

    # 6. Ruta (nodos del grafo simplificado) ──────────────────────────────────
    ruta_nodos = estaciones.iloc[i_start:i_end + 1][["nombre", "latitud", "longitud"]].to_dict("records")

    return {
        "estacion_cercana": mas_cercana["nombre"],
        "distancia_a_pie_m": round(mas_cercana["distancia"], 1),
        "tiempo_caminata_min": round(tiempo_caminata, 1),
        "tiempo_bus_min": round(tiempo_bus_final, 1),
        "tiempo_total_min": round(tiempo_total, 1),
        "factores": {
            "hora_pico": _es_hora_pico(hora),
            "dia_alto_trafico": dia in DIAS_ALTO_TRAFICO,
            "factor_hora_aplicado": f"{int(f_hora*100)}%",
            "factor_dia_aplicado": f"{int(f_dia*100)}%",
        },
        "ruta_nodos": ruta_nodos,
        "top3_estaciones": distancias[:3],
    }


# ── Clima simulado (Celda 7 – sin API key real) ───────────────────────────────
def obtener_clima_simulado() -> dict:
    """
    Simula datos climáticos de Cali. En producción reemplazar con
    llamada real a OpenWeatherMap usando la API key del proyecto.
    """
    condiciones = ["Despejado", "Nublado", "Lluvia ligera", "Lluvia moderada"]
    pesos       = [0.45, 0.30, 0.15, 0.10]
    condicion   = random.choices(condiciones, pesos)[0]

    lluvia_mm = {"Despejado": 0, "Nublado": 0,
                 "Lluvia ligera": random.uniform(0.5, 3),
                 "Lluvia moderada": random.uniform(3, 10)}[condicion]

    temperatura = round(random.uniform(18, 28), 1)
    impacto_min = round(lluvia_mm * 0.8, 1)  # cada mm agrega ~0.8 min

    return {
        "condicion": condicion,
        "temperatura_c": temperatura,
        "lluvia_mm": round(lluvia_mm, 2),
        "impacto_tiempo_min": impacto_min,
        "ciudad": "Cali",
        "nota": "Datos simulados — integrar OpenWeatherMap API en producción",
    }
