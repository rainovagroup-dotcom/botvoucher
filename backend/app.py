from flask import Flask, request, jsonify
import sqlite3

app = Flask(__name__)

def db():
    return sqlite3.connect("../bot.db", check_same_thread=False)

@app.route("/")
def home():
    return "Backend OK"

@app.route("/webhook/payment", methods=["POST"])
def payment_webhook():
    data = request.json

    order_id = data.get("order_id")
    status = data.get("status")

    if not order_id:
        return jsonify({"error": "invalid"}), 400

    conn = db()
    cur = conn.cursor()

    cur.execute(
        "SELECT telegram_id, amount, status FROM transactions WHERE order_id=?",
        (order_id,)
    )
    trx = cur.fetchone()

    if not trx:
        return jsonify({"error": "trx not found"}), 404

    telegram_id, amount, trx_status = trx

    if status == "success" and trx_status != "paid":
        cur.execute(
            "UPDATE users SET balance = balance + ? WHERE telegram_id=?",
            (amount, telegram_id)
        )
        cur.execute(
            "UPDATE transactions SET status='paid' WHERE order_id=?",
            (order_id,)
        )
        conn.commit()

    conn.close()
    return jsonify({"message": "ok"})

app.run(host="0.0.0.0", port=8080)
