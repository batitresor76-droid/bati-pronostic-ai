
import os
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
)

TOKEN = os.getenv("BOT_TOKEN")

ADMIN_LINK = "https://t.me/batibi"


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = (
        "⚽ BIENVENUE SUR BATI PRONOSTIC AI 🤖\n\n"
        "Votre laboratoire intelligent de pronostics football.\n\n"
        "🆓 /pronostic — Pronostics gratuits\n"
        "👑 /vip — Découvrir les pronostics VIP\n"
        "🔑 /activer — Activer un code VIP\n"
        "📅 /abonnement — Mon abonnement\n"
        "📊 /historique — Résultats précédents\n"
        "❓ /aide — Assistance\n\n"
        "⚠️ Les pronostics comportent toujours des risques."
    )
    await update.message.reply_text(message)


async def pronostic(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🆓 PRONOSTICS GRATUITS\n\n"
        "Les 5 pronostics quotidiens seront disponibles "
        "après la configuration du système d'analyse."
    )


async def vip(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👑 ABONNEMENT VIP\n\n"
        "Prix : 1 000 FCFA pour 7 jours.\n\n"
        "Pour payer avec Wave et obtenir votre accès, "
        "contactez l'administrateur :\n"
        f"{ADMIN_LINK}"
    )


async def activer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🔑 ACTIVATION VIP\n\n"
        "Envoyez votre code personnel ainsi :\n"
        "/activer VOTRE-CODE\n\n"
        "Le système d'activation sera ajouté prochainement."
    )


async def abonnement(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📅 Votre statut d'abonnement sera affiché "
        "après la mise en place du système VIP."
    )


async def historique(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📊 L'historique des pronostics sera disponible "
        "après la configuration du suivi des résultats."
    )


async def aide(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "❓ BESOIN D'AIDE ?\n\n"
        "Pour les paiements et les abonnements VIP :\n"
        f"{ADMIN_LINK}"
    )


def main():
    if not TOKEN:
        raise RuntimeError("La variable BOT_TOKEN est absente.")

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("pronostic", pronostic))
    app.add_handler(CommandHandler("vip", vip))
    app.add_handler(CommandHandler("activer", activer))
    app.add_handler(CommandHandler("abonnement", abonnement))
    app.add_handler(CommandHandler("historique", historique))
    app.add_handler(CommandHandler("aide", aide))

    print("BATI PRONOSTIC AI est prêt.")
    app.run_polling()


if __name__ == "__main__":
    main()
      
