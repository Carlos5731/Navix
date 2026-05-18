from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from utils.data_loader import cargar_datos
from utils.mapa import crear_mapa
from utils.modelo import calcular_ruta_optima, obtener_clima_simulado

app = Flask(__name__)
app.secret_key = "mio_uniajc_2025"

USER = "admin"
PASSWORD = "1234"

# ──────────────────────────────
#  AUTH
# ──────────────────────────────
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form["username"] == USER and request.form["password"] == PASSWORD:
            session["logged_in"] = True
            return redirect(url_for("dashboard"))
        return render_template("login.html", error="Credenciales incorrectas")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ──────────────────────────────
#  DASHBOARD
# ──────────────────────────────
@app.route("/dashboard")
def dashboard():
    if not session.get("logged_in"):
        return redirect(url_for("login"))
    estudiantes, estaciones = cargar_datos()
    mapa_html = crear_mapa(estudiantes, estaciones)
    stats = {
        "total_estudiantes": len(estudiantes),
        "total_estaciones": len(estaciones),
    }
    return render_template("dashboard.html", mapa=mapa_html, stats=stats)


# ──────────────────────────────
#  API: MODELO PREDICTIVO
# ──────────────────────────────
@app.route("/api/calcular", methods=["POST"])
def calcular():
    if not session.get("logged_in"):
        return jsonify({"error": "No autorizado"}), 401

    data = request.json
    lat = float(data.get("lat", 0))
    lon = float(data.get("lon", 0))
    hora = int(data.get("hora", 8))
    dia = data.get("dia", "Lunes")

    resultado = calcular_ruta_optima(lat, lon, hora, dia)
    return jsonify(resultado)


@app.route("/api/clima")
def clima():
    if not session.get("logged_in"):
        return jsonify({"error": "No autorizado"}), 401
    return jsonify(obtener_clima_simulado())


if __name__ == "__main__":
    app.run(debug=True)
