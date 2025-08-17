import telebot
import json
import random
import threading
import time
from telebot import types

TOKEN = "8499019920:AAHzFqodCClJUhxH-X3tvlNxuYFfcA5dnIE"
bot = telebot.TeleBot(TOKEN)

# ===========================
# Cargar productos
# ===========================
try:
    with open('productosAmazon.json', 'r', encoding='utf-8') as f:
        productos = json.load(f)
except FileNotFoundError:
    print("⚠️ No se encontró 'productosAmazon.json'")
    productos = []

# Obtener categorías únicas
categorias = sorted(set(p['categoria'] for p in productos))

# Estado por usuario (chat_id -> categoria activa)
estado_categoria = {}

# ===========================
# Funciones auxiliares
# ===========================
def enviar_producto(chat_id, producto):
    mensaje = (
        f"🛍️ *{producto.get('nombre','Sin nombre')}*\n\n"
        f"💵 Precio US$: {producto.get('precio','N/A')}\n\n"
        f"📄 {producto.get('descripcion','Sin descripción')}\n\n"
        f"🔗 [Comprar ahora]({producto.get('url','#')})"
    )
    bot.send_photo(
        chat_id,
        photo=producto.get('imagen','https://via.placeholder.com/300'),
        caption=mensaje,
        parse_mode='Markdown'
    )

def publicar_productos(chat_id, categoria):
    productos_filtrados = [p for p in productos if p['categoria'] == categoria]
    if not productos_filtrados:
        bot.send_message(chat_id, f"⚠️ No hay productos para la categoría *{categoria}*", parse_mode='Markdown')
        return

    random.shuffle(productos_filtrados)
    index = 0
    while estado_categoria.get(chat_id) == categoria:
        if index >= len(productos_filtrados):
            random.shuffle(productos_filtrados)
            index = 0
        enviar_producto(chat_id, productos_filtrados[index])
        index += 1
        time.sleep(3600)  # 1 hora entre productos

# ===========================
# Comandos del bot
# ===========================
@bot.message_handler(commands=['start'])
def start_menu(message):
    if not categorias:
        bot.send_message(message.chat.id, "⚠️ No hay categorías disponibles.")
        return
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    for cat in categorias:
        markup.add(types.KeyboardButton(f"📂 {cat}"))
    bot.send_message(message.chat.id, "📂 Elegí una categoría:", reply_markup=markup)

@bot.message_handler(commands=['help'])
def send_help(message):
    help_text = (
        "💡 Comandos disponibles:\n"
        "/start - Elegir categoría\n"
        "/oferta - Ver la oferta del momento\n"
        "/help - Mostrar esta ayuda"
    )
    bot.send_message(message.chat.id, help_text)

@bot.message_handler(commands=['oferta'])
def oferta(message):
    if not productos:
        bot.send_message(message.chat.id, "⚠️ No hay productos disponibles.")
        return
    producto = random.choice(productos)
    bot.send_message(message.chat.id, "🔥 Aquí tienes la *oferta del momento*:", parse_mode='Markdown')
    enviar_producto(message.chat.id, producto)

# ===========================
# Manejo de selección de categoría
# ===========================
@bot.message_handler(func=lambda message: any(message.text.endswith(cat) for cat in categorias))
def categoria_seleccionada(message):
    chat_id = message.chat.id
    # Limpiamos el emoji si el usuario presionó el botón
    categoria = message.text.replace("📂 ","")
    estado_categoria[chat_id] = categoria
    bot.send_message(chat_id, f"🟢 Empezando a mostrar productos de *{categoria}* cada hora...", parse_mode='Markdown')
    threading.Thread(target=publicar_productos, args=(chat_id, categoria), daemon=True).start()

# ===========================
# Mensajes que no son comandos
# ===========================
@bot.message_handler(func=lambda m: True)
def echo_all(message):
    bot.send_message(
        message.chat.id,
        "🤖 Usá /start para elegir una categoría, /oferta para ver la oferta del momento, o /help para ayuda."
    )

# ===========================
# Iniciar bot
# ===========================
if __name__ == "__main__":
    print("🤖 Bot iniciado...")
    bot.infinity_polling()
