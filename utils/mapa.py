import folium
from folium.plugins import HeatMap


def crear_mapa(estudiantes, estaciones):
    mapa = folium.Map(location=[3.4516, -76.5310], zoom_start=12,
                      tiles="CartoDB dark_matter")

    # ── Mapa de calor de estudiantes ─────────────────
    heat_data = estudiantes[["latitud", "longitud"]].values.tolist()
    if heat_data:
        HeatMap(heat_data, radius=18, blur=20, max_zoom=13,
                gradient={"0.4": "#3b82f6", "0.65": "#8b5cf6", "1": "#ec4899"}
                ).add_to(mapa)

    # ── Marcadores de estudiantes ─────────────────────
    for _, row in estudiantes.iterrows():
        folium.CircleMarker(
            location=[row["latitud"], row["longitud"]],
            radius=5,
            color="#60a5fa",
            fill=True,
            fill_color="#3b82f6",
            fill_opacity=0.7,
            popup=folium.Popup(f"<b>📍</b> {row['label']}", max_width=250),
            tooltip=row["label"],
        ).add_to(mapa)

    # ── Marcadores de estaciones E21 ──────────────────
    for _, row in estaciones.iterrows():
        folium.Marker(
            location=[row["latitud"], row["longitud"]],
            popup=folium.Popup(f"<b>🚌 {row['label']}</b>", max_width=250),
            tooltip=row["label"],
            icon=folium.Icon(color="red", icon="bus", prefix="fa"),
        ).add_to(mapa)

    # ── Línea de ruta E21 ─────────────────────────────
    coords = estaciones[["latitud", "longitud"]].values.tolist()
    if len(coords) >= 2:
        folium.PolyLine(
            coords,
            color="#f97316",
            weight=4,
            opacity=0.8,
            tooltip="Ruta E21 – MIO",
            dash_array="10 5",
        ).add_to(mapa)

    return mapa._repr_html_()
