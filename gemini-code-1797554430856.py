import os
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# Almacenamiento en memoria (sin rutas locales ni archivos externos)
estudiantes = []


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        medio_ciclo = float(request.form.get("medio_ciclo", 0))
        fin_ciclo = float(request.form.get("fin_ciclo", 0))
        asistencia = float(request.form.get("asistencia", 0))
        recuperacion_raw = request.form.get("recuperacion", "").strip()

        promedio = round((medio_ciclo + fin_ciclo) / 2, 2)
        nota_rec = None
        nota_final = promedio
        estado = ""
        categoria = ""  # Para el resumen (aprobado / reprobado)

        if asistencia < 70:
            estado = "Reprueba por faltas"
            categoria = "reprobado"
        elif promedio >= 7:
            estado = "Aprueba"
            categoria = "aprobado"
        elif promedio >= 5:
            if recuperacion_raw != "":
                nota_rec = float(recuperacion_raw)
                nota_final = round((promedio + nota_rec) / 2, 2)
                if nota_final >= 7:
                    estado = "Aprueba en recuperación"
                    categoria = "aprobado"
                else:
                    estado = "Reprueba en recuperación"
                    categoria = "reprobado"
            else:
                estado = "Debe dar recuperación"
                categoria = "reprobado"
        else:
            estado = "Reprueba por notas"
            categoria = "reprobado"

        estudiantes.append({
            "nombre": nombre,
            "medio_ciclo": medio_ciclo,
            "fin_ciclo": fin_ciclo,
            "promedio": promedio,
            "asistencia": asistencia,
            "recuperacion": nota_rec if nota_rec is not None else "-",
            "nota_final": nota_final,
            "estado": estado,
            "categoria": categoria
        })
        return redirect(url_for("index"))

    total = len(estudiantes)
    aprobados = sum(1 for e in estudiantes if e["categoria"] == "aprobado")
    reprobados = sum(1 for e in estudiantes if e["categoria"] == "reprobado")

    return render_template(
        "index.html",
        estudiantes=estudiantes,
        total=total,
        aprobados=aprobados,
        reprobados=reprobados
    )


@app.route("/limpiar", methods=["POST"])
def limpiar():
    estudiantes.clear()
    return redirect(url_for("index"))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)