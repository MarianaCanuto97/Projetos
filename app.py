from flask import Flask, render_template, request, redirect, flash
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = "buffet_abade_secret"

def conectar():
    return sqlite3.connect("agendamentos.db")

def criar_tabela():
    with conectar() as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS agendamentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente TEXT NOT NULL,
            data TEXT NOT NULL,
            hora TEXT,
            tipo_evento TEXT,
            observacoes TEXT
        )
        """)

criar_tabela()

@app.route("/")
def index():
    with conectar() as conn:
        agendamentos = conn.execute(
            "SELECT id, cliente, data, hora, tipo_evento, observacoes FROM agendamentos ORDER BY data"
        ).fetchall()
    return render_template("index.html", agendamentos=agendamentos)

@app.route("/novo", methods=["GET", "POST"])
def novo():
    if request.method == "POST":
        cliente = request.form["cliente"]
        data = request.form["data"]
        hora = request.form["hora"]
        tipo_evento = request.form["tipo_evento"]
        observacoes = request.form["observacoes"]

        with conectar() as conn:
            existe = conn.execute(
                "SELECT * FROM agendamentos WHERE data = ?", (data,)
            ).fetchone()

            if existe:
                flash("⚠️ Já existe um evento agendado para esta data!")
                return redirect("/novo")

            conn.execute(
                "INSERT INTO agendamentos (cliente, data, hora, tipo_evento, observacoes) VALUES (?, ?, ?, ?, ?)",
                (cliente, data, hora, tipo_evento, observacoes),
            )
            conn.commit()
            flash("✅ Agendamento criado com sucesso!")
            return redirect("/")

    return render_template("novo.html")

@app.route("/excluir/<int:id>")
def excluir(id):
    with conectar() as conn:
        conn.execute("DELETE FROM agendamentos WHERE id = ?", (id,))
        conn.commit()
    flash("❌ Agendamento excluído.")
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)
