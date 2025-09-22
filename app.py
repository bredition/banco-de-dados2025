from flask import Flask, render_template, request, redirect, session, url_for
from pymongo import MongoClient
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "chave_super_secreta"  # usada para sessões

# Conexão com MongoDB (ajuste a URL se necessário)
client = MongoClient("mongodb://localhost:27017/")
db = client["login_app"]
users = db["users"]

# Criar usuário inicial de teste (executa só se não existir)
if users.count_documents({"email": "teste@email.com"}) == 0:
    users.insert_one({
        "email": "teste@email.com",
        "password": generate_password_hash("1234")  # senha: 1234
    })

@app.route("/")
def index():
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        user = users.find_one({"email": email})
        if user and check_password_hash(user["password"], password):
            session["user"] = email
            return redirect(url_for("logado"))
        else:
            return redirect(url_for("deslogado"))
    return render_template("login.html")

@app.route("/logado")
def logado():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("logado.html", user=session["user"])

@app.route("/deslogado")
def deslogado():
    return render_template("deslogado.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)
