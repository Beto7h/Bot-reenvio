import asyncio
import json
from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton

# Carga de credenciales desde variables de entorno (configúralas en Koyeb)
import os
API_ID = int(os.environ.get("API_ID"))
API_HASH = os.environ.get("API_HASH")
SESSION_STRING = os.environ.get("SESSION_STRING")

app = Client("my_bot", api_id=API_ID, api_hash=API_HASH, session_string=SESSION_STRING)

# Control de procesos
process = {"running": False}

@app.on_message(filters.command("start") & filters.me)
async def start(client, message):
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("🔗 Canal Destino", callback_data="set_dest")],
        [InlineKeyboardButton("⏮ Inicio", callback_data="set_start"), InlineKeyboardButton("⏭ Fin", callback_data="set_end")],
        [InlineKeyboardButton("🚀 INICIAR REENVÍO", callback_data="run")]
    ])
    await message.reply("🤖 **Bot de Reenvío Activo**\nConfigura los parámetros:", reply_markup=kb)

@app.on_callback_query()
async def cb(client, query):
    if query.data == "run":
        process["running"] = True
        # Aquí cargarías de tu config.json los IDs y ejecutarías el bucle
        await query.message.reply("✅ Proceso iniciado...")
    elif query.data == "cancel":
        process["running"] = False
        await query.answer("🛑 Detenido", show_alert=True)

# Lógica de reenvío con barra de progreso
async def forwarder(client, chat_origen, chat_destino, start, end):
    cancel_btn = InlineKeyboardMarkup([[InlineKeyboardButton("❌ CANCELAR", callback_data="cancel")]])
    msg = await client.send_message("me", "⏳ Iniciando...", reply_markup=cancel_btn)
    
    for i in range(start, end + 1):
        if not process["running"]: break
        await client.copy_message(chat_destino, chat_origen, i)
        if i % 5 == 0: await msg.edit(f"Enviando... {i}/{end}", reply_markup=cancel_btn)
        if i % 100 == 0: await asyncio.sleep(45)

app.run()
