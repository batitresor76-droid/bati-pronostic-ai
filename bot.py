import os
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

TOKEN = os.getenv("BOT_TOKEN")

if not TOKEN:
    raise ValueError("BOT_TOKEN manquant sur le serveur.")

bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=["start"])
def start(message):
    clavier = InlineKeyboardMarkup()
    clavier.add(InlineKeyboardButton("⚽ Pronostics gratuits", callback_data="free"))
    clavier.add(InlineKeyboardButton("👑 Espace VIP", callback_data="vip"))
    clavier.add(InlineKeyboardButton("📊 Historique", callback_data="history"))

    bot.send_message(
        message.chat.id,
        "⚽ Bienvenue sur BATI PRONOSTIC AI !\n\n"
        "Votre laboratoire intelligent de pronostics football.\n\n"
        "Choisissez une rubrique :",
        reply_markup=clavier
    )

@bot.callback_query_handler(func=lambda call: True)
def boutons(call):
    if call.data == "free":
        texte = "⚽ Les 5 pronostics gratuits seront publiés ici."
    elif call.data == "vip":
        texte = "👑 VIP : 1 000 FCFA pour 7 jours.\n\n"
        texte += "Pour payer via Wave, contactez @batibi."
        texte += "\nAprès vérification du paiement, vous recevrez votre code VIP."
    else:
        texte = "📊 L'historique des résultats sera affiché ici."

    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, texte)

@bot.message_handler(commands=["aide"])
def aide(message):
    bot.reply_to(message, "Utilisez /start pour ouvrir le menu principal.")

print("BATI PRONOSTIC AI est en démarrage...")
bot.infinity_polling()
        
