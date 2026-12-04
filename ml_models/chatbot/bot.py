import os
from datetime import datetime

import telebot
from telebot import types

# Token: lo ideal es guardarlo en una variable de entorno (TELEGRAM_TOKEN).
# Si no existe, reemplaza 'TU_TOKEN_AQUI' por el token que te dio BotFather.
TOKEN = os.getenv('TELEGRAM_TOKEN') or '9221547598:AAHQoAW4Er4P7EQJtUkEc2yAgGkBR-hMdDw'
bot = telebot.TeleBot(TOKEN)

# Respuestas por palabra clave (puedes agregar las que quieras)
RESPUESTAS = {

    'oe': '¡Hola! 👋 ¿En qué puedo ayudarte?',
    'jarvis': '¡Hola! 👋 ¿En qué puedo ayudarte?',
    'ayudame': '¡Claro! 😊 ¿Qué necesitas?',
    'hola': '¡Hola! 👋 ¿En qué puedo ayudarte?',
    'buenos días': '¡Buenos días! ☀️ ¿Cómo te puedo ayudar?',
    'buenas tardes': '¡Buenas tardes! 🌤️ ¿Cómo te puedo ayudar?',
    'buenas noches': '¡Buenas noches! 🌙 ¿Cómo te puedo ayudar?',
    'gracias': '¡Con gusto! 😊',
    'adiós': '¡Hasta pronto! 👋',
    'chao': '¡Hasta pronto! 👋',
}


def menu_principal():
    """Crea el menú con botones debajo del mensaje."""
    teclado = types.InlineKeyboardMarkup(row_width=2)
    teclado.add(
        types.InlineKeyboardButton('ℹ️ Información', callback_data='info'),
        types.InlineKeyboardButton('🕒 Hora', callback_data='hora'),
        types.InlineKeyboardButton('❓ Ayuda', callback_data='ayuda'),
        types.InlineKeyboardButton('📞 Contacto', callback_data='contacto'),
    )
    return teclado


TEXTO_AYUDA = (
    'Comandos disponibles:\n'
    '/start - Iniciar el bot\n'
    '/menu - Mostrar el menú de opciones\n'
    '/hora - Ver la fecha y la hora\n'
    '/help - Ver esta ayuda'
)


# --- Comandos ---
@bot.message_handler(commands=['start'])
def enviar_bienvenida(message):
    nombre = message.from_user.first_name
    bot.send_message(
        message.chat.id,
        f'¡Hola, {nombre}! 👋 Soy tu chatbot de Telegram hecho en Python.\n'
        'Elige una opción del menú o escríbeme algo:',
        reply_markup=menu_principal(),
    )


@bot.message_handler(commands=['help'])
def enviar_ayuda(message):
    bot.reply_to(message, TEXTO_AYUDA)


@bot.message_handler(commands=['menu'])
def mostrar_menu(message):
    bot.send_message(message.chat.id, 'Menú de opciones:', reply_markup=menu_principal())


@bot.message_handler(commands=['hora'])
def enviar_hora(message):
    ahora = datetime.now().strftime('%d/%m/%Y %H:%M:%S')
    bot.reply_to(message, f'🕒 Fecha y hora actual: {ahora}')


# --- Botones del menú ---
@bot.callback_query_handler(func=lambda call: True)
def manejar_botones(call):
    if call.data == 'info':
        texto = 'ℹ️ Soy un chatbot básico creado con Python y la librería pyTelegramBotAPI.'
    elif call.data == 'hora':
        texto = '🕒 ' + datetime.now().strftime('%d/%m/%Y %H:%M:%S')
    elif call.data == 'ayuda':
        texto = TEXTO_AYUDA
    elif call.data == 'contacto':
        texto = '📞 Contacto: escribe aquí tu correo o tu usuario de contacto.'
    else:
        texto = 'Opción no reconocida.'

    bot.answer_callback_query(call.id)  # quita el "cargando" del botón
    bot.send_message(call.message.chat.id, texto)


# --- Mensajes de texto normales ---
@bot.message_handler(func=lambda message: True)
def responder_texto(message):
    texto = message.text.lower()

    for palabra, respuesta in RESPUESTAS.items():
        if palabra in texto:
            bot.reply_to(message, respuesta)
            return

    bot.reply_to(
        message,
        'No entendí ese mensaje 🤔. Usa /menu para ver lo que puedo hacer.',
    )


if __name__ == '__main__':
    print('Iniciando el bot...')
    bot.infinity_polling()