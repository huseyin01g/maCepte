from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from twilio.rest import Client

app = Flask(__name__)
app.secret_key = "super_secret_key"

# Veritabanı bağlantısı
def connect_db(db_name="futbol.db"):
    return sqlite3.connect(db_name)

# Oyuncu getirici
def get_player(isim):
    conn = sqlite3.connect("futbol.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM players WHERE name = ?", (isim,))
    row = cursor.fetchone()
    conn.close()
    if row:
        columns = [desc[0] for desc in cursor.description]
        return dict(zip(columns, row))
    return None

# Autocomplete endpointi
@app.route("/autocomplete")
def autocomplete():
    q = request.args.get("q", "").strip()
    if not q:
        return jsonify([])

    conn = sqlite3.connect("futbol.db")
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM players WHERE name LIKE ?", (f"{q}%",))
    names = [row[0] for row in cursor.fetchall()]
    conn.close()
    return jsonify(names)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"].strip()
        hashed_password = generate_password_hash(password)

        conn = sqlite3.connect("user.db")
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, hashed_password))
            conn.commit()
            conn.close()
            flash("✅ Kayıt başarılı! Giriş yapabilirsiniz.", "success")
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            flash("⚠️ Bu kullanıcı adı zaten alınmış!", "danger")
            conn.close()

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"].strip()

        conn = sqlite3.connect("user.db")
        cursor = conn.cursor()
        cursor.execute("SELECT password FROM users WHERE username = ?", (username,))
        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user[0], password):
            session["user"] = username
            flash("✅ Giriş başarılı!", "success")
            return redirect(url_for("index"))
        else:
            flash("⚠️ Kullanıcı adı veya şifre yanlış!", "danger")

    return render_template("login.html")

@app.route("/logout")
def logout():
    session.pop("user", None)
    flash("👋 Çıkış yapıldı!", "info")
    return redirect(url_for("login"))

@app.route("/")
def home():
    return redirect(url_for("login"))

@app.route("/index", methods=["GET", "POST"])
def index():
    if "user" not in session:
        flash("⚠️ Lütfen önce giriş yapın!", "warning")
        return redirect(url_for("login"))

    mesaj = None
    sonuçlar = {}

    if request.method == "POST":
        isim = request.form["isim"].strip()
        oyuncu = get_player(isim)

        if not oyuncu:
            mesaj = "⚠️ Oyuncu bulunamadı."
        else:
            position = oyuncu.get("position", "")
            minutes = oyuncu.get("minutes_played", 0) or 0

            if minutes == 0:
                mesaj = "⚠️ Oyuncunun dakika bilgisi yok. Hesaplama yapılamaz."
            else:
                etkikat = min(1, minutes / 90)

                # Temel veriler
                goals = oyuncu.get("goals", 0) or 0
                assists = oyuncu.get("assists", 0) or 0
                key_passes = oyuncu.get("key_passes", 0) or 0
                duels_won = oyuncu.get("duels_won", 0) or 0
                aerials = oyuncu.get("aerial_duels_won", 0) or 0
                interceptions = oyuncu.get("interceptions", 0) or 0
                tackles = oyuncu.get("tackles", 0) or 0
                saves = oyuncu.get("saves", 0) or 0
                dribbles = oyuncu.get("dribbles", 0) or 0
                yellow = oyuncu.get("yellow_cards", 0) or 0
                red = oyuncu.get("red_cards", 0) or 0

                if position == "Midfielder":
                    sonuçlar["Ofansif Orta Saha"] = round((goals * 80 + assists * 60 + key_passes * 10) / minutes * etkikat, 2)
                    sonuçlar["Defansif Orta Saha"] = round((tackles * 50 + duels_won * 10 + interceptions) / minutes * etkikat, 2)

                elif position == "Defender":
                    stopper = (duels_won * 20 + aerials * 10 + interceptions * 10 + tackles * 30) - (yellow + red * 2)
                    bek = (tackles * 30 + assists * 90 + duels_won * 30) - (yellow + red * 2)
                    sonuçlar["Stoper"] = round((stopper / minutes) * etkikat, 2)
                    sonuçlar["Sağ/Sol Bek"] = round((bek / minutes) * etkikat, 2)

                elif position == "Attacker":
                    kanat = (goals * 80 + assists * 90 + dribbles * 30 + key_passes * 20) - (yellow + red * 2)
                    santrafor = (goals * 120 + assists * 60 + aerials * 30) - (yellow + red * 2)
                    sonuçlar["Sağ/Sol Kanat"] = round((kanat / minutes) * etkikat, 2)
                    sonuçlar["Santrafor"] = round((santrafor / minutes) * etkikat, 2)

                elif position == "Goalkeeper":
                    kaleci = (saves * 150 + duels_won + interceptions) - (yellow + red * 2)
                    sonuçlar["Kaleci"] = round((kaleci / minutes) * etkikat, 2)

    return render_template("index.html", mesaj=mesaj, sonuçlar=sonuçlar)

@app.route("/admin", methods=["GET", "POST"])
def admin():
    if "user" not in session:
        flash("⚠️ Lütfen önce giriş yapın!", "warning")
        return redirect(url_for("login"))

    mesaj = None
    if request.method == "POST":
        data = tuple(request.form.values())
        conn = sqlite3.connect("futbol.db")
        cursor = conn.cursor()
        cursor.execute("""INSERT INTO players VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""", data)
        conn.commit()
        conn.close()
        mesaj = "✅ Oyuncu başarıyla eklendi!"

    return render_template("admin.html", mesaj=mesaj)

@app.route("/karsilastir", methods=["GET", "POST"])
def karsilastir():
    if "user" not in session:
        flash("⚠️ Lütfen önce giriş yapın!", "warning")
        return redirect(url_for("login"))

    oyuncular = []
    if request.method == "POST":
        isim1, isim2 = request.form.get("isim1").strip(), request.form.get("isim2").strip()
        oyuncu1, oyuncu2 = get_player(isim1), get_player(isim2)
        if oyuncu1 and oyuncu2:
            oyuncular = [oyuncu1, oyuncu2]

    return render_template("karsilastir.html", oyuncular=oyuncular)

# Şifre sıfırlama - Şifremi Unuttum
@app.route("/reset_password", methods=["GET", "POST"])
def reset_password():
    if request.method == "POST":
        phone_number = request.form["phone_number"].strip()

        # SMS doğrulama kodu gönder
        verification_sid = send_verification_code(phone_number)

        # Twilio SID'yi oturumda sakla (geçici)
        session["verification_sid"] = verification_sid
        session["phone_number"] = phone_number

        return redirect(url_for("verify_reset_code"))

    return render_template("reset_password.html")

# Doğrulama kodu kontrolü
@app.route("/verify_reset_code", methods=["GET", "POST"])
def verify_reset_code():
    if request.method == "POST":
        verification_code = request.form["verification_code"].strip()

        # Doğrulama kodunu kontrol et
        if session.get("verification_sid"):
            client = Client(account_sid, auth_token)
            verification = client.verify \
                .v2 \
                .services('VAa6869e7f5a49f11da964440f5b6ec5d0') \
                .verification_checks \
                .create(to=session["phone_number"], code=verification_code)

            if verification.status == "approved":
                flash("✅ Doğrulama başarılı! Şifrenizi değiştirebilirsiniz.", "success")
                return redirect(url_for("change_password"))
            else:
                flash("⚠️ Geçersiz doğrulama kodu!", "danger")

    return render_template("verify_code.html")

# Yeni şifreyi güncelleme
@app.route("/forgot_password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        username = request.form["username"].strip()
        new_password = request.form["new_password"].strip()
        confirm_password = request.form["confirm_password"].strip()

        if new_password != confirm_password:
            flash("⚠️ Şifreler eşleşmiyor!", "danger")
            return redirect(url_for("forgot_password"))

        conn = sqlite3.connect("user.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        user = cursor.fetchone()
        conn.close()

        if user:
            hashed_password = generate_password_hash(new_password)
            conn = sqlite3.connect("user.db")
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET password = ? WHERE username = ?", (hashed_password, username))
            conn.commit()
            conn.close()
            flash("✅ Şifreniz başarıyla değiştirildi.", "success")
            return redirect(url_for("login"))
        else:
            flash("⚠️ Kullanıcı bulunamadı.", "danger")
            return redirect(url_for("forgot_password"))

    return render_template("forgot_password.html")


if __name__ == "__main__":
    app.run(debug=True)



