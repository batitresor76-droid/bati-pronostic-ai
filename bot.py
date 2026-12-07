import os
import sqlite3
import secrets
import string
from datetime import datetime, timedelta, timezone

import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

TOKEN = os.getenv("BOT_TOKEN")
ADMIN = os.getenv("ADMIN_USERNAME", "batibi").lower().lstrip("@")

if not TOKEN:
    raise RuntimeError("BOT_TOKEN manquant sur le serveur")

bot = telebot.TeleBot(TOKEN, parse_mode="HTML")

db = sqlite3.connect("bati_pronostic.db", check_same_thread=False)
db.row_factory = sqlite3.Row

db.execute("""CREATE TABLE IF NOT EXISTS users (
 user_id INTEGER PRIMARY KEY, username TEXT, vip_until TEXT)""")
db.execute("""CREATE TABLE IF NOT EXISTS codes (
 code TEXT PRIMARY KEY, days INTEGER, used_by INTEGER)""")
db.execute("""CREATE TABLE IF NOT EXISTS picks (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 category TEXT, content TEXT, result TEXT DEFAULT 'En attente')""")
db.commit()


def admin(message):
    return bool(message.from_user.username and
                message.from_user.username.lower() == ADMIN)


def vip(user_id):
    row = db.execute(
        "SELECT vip_until FROM users WHERE user_id=?", (user_id,)
    ).fetchone()
    if not row or not row["vip_until"]:
        return False
    return datetime.fromisoformat(row["vip_until"]) > datetime.now(timezone.utc)


def save_user(user):
    db.execute(
        "INSERT OR IGNORE INTO users(user_id,username) VALUES(?,?)",
        (user.id, user.username or "")
    )
    db.commit()


def menu():
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("⚽ Pronostics gratuits", callback_data="free"))
    kb.add(InlineKeyboardButton("👑 Espace VIP", callback_data="vip"))
    kb.add(InlineKeyboardButton("📊 Historique", callback_data="history"))
    kb.add(InlineKeyboardButton("💳 Acheter VIP", url="https://t.me/batibi"))
    return kb


@bot.message_handler(commands=["start"])
def start(message):
    save_user(message.from_user)
    bot.send_message(
        message.chat.id,
        "⚽ <b>Bienvenue sur BATI PRONOSTIC AI !</b>\n\n"
        "5 pronostics gratuits et un espace VIP.\n"
        "Aucun pari n'est garanti. Les paris comportent des risques.",
        reply_markup=menu()
    )


@bot.callback_query_handler(func=lambda c: c.data in ["free", "vip", "history"])
def buttons(call):
    bot.answer_callback_query(call.id)

    if call.data == "free":
        row = db.execute(
            "SELECT content FROM picks WHERE category='free' ORDER BY id DESC LIMIT 1"
        ).fetchone()
        msg = row["content"] if row else "Aucun pronostic gratuit publié."

    elif call.data == "vip":
        if vip(call.from_user.id):
            row = db.execute(
                "SELECT content FROM picks WHERE category='vip' ORDER BY id DESC LIMIT 1"
            ).fetchone()
            msg = row["content"] if row else "Aucun pronostic VIP publié."
        else:
            msg = ("👑 VIP : 1 000 FCFA pour 7 jours.\n\n"
                   "Pour payer avec Wave, contacte @batibi.\n"
                   "Après vérification du paiement, tu recevras un code personnel.\n"
                   "Active-le avec /activer TON_CODE.")

    else:
        rows = db.execute(
            "SELECT category,result,content FROM picks ORDER BY id DESC LIMIT 10"
        ).fetchall()
        msg = "Historique vide." if not rows else "\n\n".join(
            f"{r['category'].upper()} — {r['result']}\n{r['content']}"
            for r in rows
        )

    bot.send_message(call.message.chat.id, msg)


@bot.message_handler(commands=["pronostic"])
def pronostic(message):
    row = db.execute(
        "SELECT content FROM picks WHERE category='free' ORDER BY id DESC LIMIT 1"
    ).fetchone()
    bot.reply_to(message, row["content"] if row else "Aucun pronostic publié.")


@bot.message_handler(commands=["vip"])
def espace_vip(message):
    if vip(message.from_user.id):
        row = db.execute(
            "SELECT content FROM picks WHERE category='vip' ORDER BY id DESC LIMIT 1"
        ).fetchone()
        bot.reply_to(message, row["content"] if row else "Aucun pronostic VIP publié.")
    else:
        bot.reply_to(message, "VIP : 1 000 FCFA / 7 jours. Contacte @batibi pour payer par Wave.")


@bot.message_handler(commands=["activer"])
def activer(message):
    parts = message.text.split(maxsplit=1)
    if len(parts) != 2:
        bot.reply_to(message, "Utilisation : /activer TON_CODE")
        return

    code = parts[1].strip().upper()
    row = db.execute("SELECT * FROM codes WHERE code=?", (code,)).fetchone()

    if not row:
        bot.reply_to(message, "❌ Code invalide.")
        return
    if row["used_by"] is not None:
        bot.reply_to(message, "❌ Ce code a déjà été utilisé.")
        return

    expiry = datetime.now(timezone.utc) + timedelta(days=row["days"])
    db.execute("UPDATE codes SET used_by=? WHERE code=?", (message.from_user.id, code))
    db.execute(
        "INSERT INTO users(user_id,username,vip_until) VALUES(?,?,?) "
        "ON CONFLICT(user_id) DO UPDATE SET vip_until=excluded.vip_until",
        (message.from_user.id, message.from_user.username or "", expiry.isoformat())
    )
    db.commit()
    bot.reply_to(message, "✅ VIP activé pour 7 jours !")


@bot.message_handler(commands=["abonnement"])
def abonnement(message):
    bot.reply_to(message, "👑 Ton VIP est actif." if vip(message.from_user.id)
                  else "Aucun VIP actif. Contacte @batibi.")


@bot.message_handler(commands=["generer_code"])
def generer_code(message):
    if not admin(message):
        return

    parts = message.text.split()
    try:
        days = int(parts[1]) if len(parts) > 1 else 7
        if not 1 <= days <= 365:
            raise ValueError()
    except ValueError:
        bot.reply_to(message, "Utilisation : /generer_code 7")
        return

    code = "BATI-" + "".join(
        secrets.choice(string.ascii_uppercase + string.digits)
        for _ in range(10)
    )
    db.execute("INSERT INTO codes(code,days) VALUES(?,?)", (code, days))
    db.commit()
    bot.reply_to(message, f"Code VIP créé pour {days} jours :\n<code>{code}</code>")


def publier(message, category):
    if not admin(message):
        return
    contenu = message.text.partition(" ")[2].strip()
    if not contenu:
        bot.reply_to(message, "Ajoute les pronostics après la commande.")
        return
    db.execute(
        "INSERT INTO picks(category,content) VALUES(?,?)",
        (category, contenu)
    )
    db.commit()
    bot.reply_to(message, "✅ Publication enregistrée.")


@bot.message_handler(commands=["publier_gratuit"])
def publier_gratuit(message):
    publier(message, "free")


@bot.message_handler(commands=["publier_vip"])
def publier_vip(message):
    publier(message, "vip")


@bot.message_handler(commands=["resultat"])
def resultat(message):
    if not admin(message):
        return
    parts = message.text.split(maxsplit=1)
    if len(parts) != 2 or parts[1].lower() not in [
        "gagné", "perdu", "annulé", "en attente"
    ]:
        bot.reply_to(message, "Exemple : /resultat gagné")
        return
    db.execute(
        "UPDATE picks SET result=? WHERE id=(SELECT MAX(id) FROM picks)",
        (parts[1].capitalize(),)
    )
    db.commit()
    bot.reply_to(message, "✅ Résultat mis à jour.")


@bot.message_handler(commands=["historique"])
def historique(message):
    rows = db.execute(
        "SELECT category,result,content FROM picks ORDER BY id DESC LIMIT 10"
    ).fetchall()
    if not rows:
        bot.reply_to(message, "Historique vide.")
        return
    texte = "\n\n".join(
        f"{r['category'].upper()} — {r['result']}\n{r['content']}"
        for r in rows
    )
    bot.reply_to(message, texte)


@bot.message_handler(commands=["aide"])
def aide(message):
    bot.reply_to(message,
        "/start — Menu\n"
        "/pronostic — Pronostics gratuits\n"
        "/vip — Espace VIP\n"
        "/activer CODE — Activer VIP\n"
        "/abonnement — Vérifier VIP\n"
        "/historique — Historique\n\n"
        "ADMIN :\n"
        "/generer_code 7\n"
        "/publier_gratuit texte\n"
        "/publier_vip texte\n"
        "/resultat gagné"
    )


print("BATI PRONOSTIC AI démarre...")
bot.infinity_polling(skip_pending=True)
