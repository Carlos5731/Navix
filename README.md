# Sistema MIO – UNIAJC
**Herramienta de software basada en un modelo matemático predictivo  
para el apoyo de la movilidad vial – Institución Universitaria Antonio José Camacho**

---

## Estructura del proyecto

```
mio_app/
├── app.py                  ← Servidor Flask (punto de entrada)
├── requirements.txt
├── data/
│   ├── estaciones_E21.xlsx ← 17 estaciones Ruta E21 con coordenadas
│   └── estudiantes_geo.xlsx← Direcciones geolocalizadas de estudiantes
├── utils/
│   ├── data_loader.py      ← Carga y limpia los Excel
│   ├── mapa.py             ← Genera el mapa Folium (mapa de calor + marcadores)
│   └── modelo.py           ← Modelo predictivo (estación más cercana, tiempo estimado)
└── templates/
    ├── login.html
    └── dashboard.html
```

---

## Instalación y ejecución

```bash
# 1. Crear entorno virtual
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux/Mac

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Ejecutar
python app.py
```

Abre http://localhost:5000  
**Usuario:** admin | **Contraseña:** 1234

---

## Cómo funciona el modelo predictivo

### Datos de entrada
| Variable | Descripción |
|----------|-------------|
| Latitud / Longitud | Ubicación del estudiante |
| Hora de salida (0–23) | Determina si es hora pico (6–9 h, 17–19 h) |
| Día de la semana | Lunes/Miércoles/Viernes = mayor congestión |

### Cálculo (equivalente a las celdas del Colab)
1. **Estación más cercana** → Fórmula de Haversine sobre las 17 estaciones E21
2. **Tiempo caminando** → distancia / 83 m·min⁻¹ (≈5 km/h)
3. **Tiempo en bus** → suma de segmentos de la ruta E21 entre la estación de abordaje y Torre de Cali (zona UNIAJC)
4. **Factores de ajuste:**
   - +20 % en hora pico
   - +15 % en días de alto tráfico
5. **Variabilidad:** `numpy.random.normal(μ, σ=0.8)` — modelo estocástico (Celda 6)
6. **Clima:** simulado (integrar OpenWeatherMap API key en `utils/modelo.py`)

### Fórmula resumen
```
T_total = T_caminata + Normal( T_bus × (1 + f_hora + f_día) , σ )
```

---

## Agregar tu API key de OpenWeatherMap

En `utils/modelo.py`, función `obtener_clima_simulado()`,  
reemplazar el return simulado por:

```python
import requests
url = f"http://api.openweathermap.org/data/2.5/weather?q=Cali&appid=TU_API_KEY&units=metric"
response = requests.get(url).json()
lluvia_mm = response.get("rain", {}).get("1h", 0)
temperatura = response["main"]["temp"]
...
```

---

## Archivos de datos compatibles

| Archivo | Uso |
|---------|-----|
| `direcciones_estaciones_MIO_ruta_E21.xlsx` | Estaciones (renombrar a `estaciones_E21.xlsx`) |
| `direcciones_geolocalizadas.xlsx` | Estudiantes geolocalizados (`estudiantes_geo.xlsx`) |
| `estudiantes_direcciones_cali.csv` | Direcciones sin geolocalizar (requiere geocoding) |
| `direcciones_estudiantes_reales.xlsx` | Direcciones reales por barrio |
