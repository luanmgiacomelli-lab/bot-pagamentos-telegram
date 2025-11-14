import logging
from flask import Flask, request
import requests
import telegram
from telegram.ext import Dispatcher, MessageHandler, Filters, CommandHandler

# =============================
# CONFIGURAÇÕES PRINCIPAIS
# =============================

TELEGRAM_TOKEN = "8084349869:AAE-VrGFms_s6ARrEbjTRoAIRGzwrXci4HY"
ASAAS_TOKEN = "COLE_SEU_TOKEN_DO_ASAAS_AQUI"
VALOR_CURSO = 27.90
LINK_CURSO = "https://chat.whatsapp.com/BjkXEJhzdhC3AbkSqbqZx3"

# =============================
# INICIAR BOT
# =============================

app = Flask(__name__)
bot = telegram.Bot(token=TELEGRAM_TOKEN)

# =============================
# FUNÇÃO PARA CRIAR COBRANÇA PIX NO ASAAS
# =============================

def gerar_pix(nome, cpf):
    url = "https://www.asaas.com/api/v3/payments"
    
    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json",
        "access_token": ASAAS_TOKEN
    }

    payload = {
        "billingType": "PIX",
        "name": nome,
        "customer": cpf,
        "value": VALOR_CURSO,
        "dueDate": "2099-12-31"
    }

    response = requests.post(url, json=payload, headers=headers)
    data = response.json()
    
    try:
        return data["pixQrCodeImage"]
    except:
        return None

# =============================
# COMANDO /start
# =============================

def start(update, context):
    update.message.reply_text(
        "👋 Olá! Bem-vindo ao bot do curso!\n\n"
        "Clique no botão abaixo para gerar o PIX automático.\n\n"
        "Digite: *comprar*"
    )

# =============================
# QUANDO A PESSOA DIGITA 'comprar'
# =============================

def comprar(update, context):
    update.message.reply_text("🔍 Gerando seu PIX...")

    nome = "Cliente"
    cpf = "00000000000"

    pix_img = gerar_pix(nome, cpf)

    if pix_img:
        update.message.reply_text("🚀 Pague com PIX usando o QR Code abaixo:")
        update.message.reply_photo(pix_img)
        update.message.reply_text("Depois que o pagamento for aprovado, você receberá o link do curso automaticamente.")
    else:
        update.message.reply_text("❌ Erro ao gerar o PIX. Tente novamente.")

# =============================
# WEBHOOK DO ASAAS (quando paga)
# =============================

@app.route("/asaas", methods=["POST"])
def asaas_webhook():
    data = request.json
    
    if data.get("event") == "PAYMENT_CONFIRMED":
        chat_id = data["payment"]["description"]
        bot.send_message(chat_id, f"🎉 Pagamento aprovado!\n\nAqui está o link do curso:\n{LINK_CURSO}")

    return "ok"

# =============================
# WEBHOOK DO TELEGRAM
# =============================

@app.route(f"/{TELEGRAM_TOKEN}", methods=["POST"])
def telegram_webhook():
    update = telegram.Update.de_json(request.get_json(force=True), bot)
    dp.process_update(update)
    return "ok"

# =============================
# DISPATCHER
# =============================

dp = Dispatcher(bot, None)
dp.add_handler(CommandHandler("start", start))
dp.add_handler(MessageHandler(Filters.regex("(?i)comprar"), comprar))

# =============================
# RODAR LOCAL
# =============================

if __name__ == "__main__":
    app.run(port=5000, debug=True)
