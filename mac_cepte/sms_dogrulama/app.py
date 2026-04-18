from flask import Flask, render_template, request, redirect, url_for, session
from twilio.rest import Client
import os

app = Flask(__name__)
app.secret_key = "supersecretkey"  # üretim ortamında gizli tut!

# Twilio ayarları
account_sid = 'AC8f72271b3bb91ce092ce786245e0f049'
auth_token = '3fc374dae12e7b2b8cd0cc7994e307a2'
verify_service_sid = 'VAa6869e7f5a49f11da964440f5b6ec5d0'

client = Client(account_sid, auth_token)

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        phone = request.form["phone"]
        session["phone"] = phone

        verification = client.verify \
            .v2.services(verify_service_sid) \
            .verifications \
            .create(to=phone, channel="sms")

        return redirect(url_for("verify"))

    return render_template("index.html")

@app.route("/verify", methods=["GET", "POST"])
def verify():
    if request.method == "POST":
        code = request.form["code"]
        phone = session.get("phone")

        verification_check = client.verify \
            .v2.services(verify_service_sid) \
            .verification_checks \
            .create(to=phone, code=code)

        if verification_check.status == "approved":
            return redirect(url_for("reset_password"))
        else:
            return "Kod yanlış. Lütfen tekrar deneyin.", 400

    return render_template("verify.html")

@app.route("/reset-password", methods=["GET", "POST"])
def reset_password():
    if request.method == "POST":
        new_password = request.form["password"]
        return f"Şifreniz başarıyla sıfırlandı: {new_password}"

    return render_template("reset_password.html")

if __name__ == "__main__":
    app.run(debug=True)
