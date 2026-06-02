import asyncio
import os
import discord
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()

# ==========================================
# MIRROR MAP / MAPA DE ESPEJO
# ==========================================
# Maps source channels to their mirror destinations (source_id: destination_id).
# Mapea canales fuente a sus destinos espejo (id_fuente: id_destino).
#
# Add as many pairs as you need / Añade tantos pares como necesites.
MIRROR_MAP = {
    int(os.getenv("MIRROR_CH_1_SRC")): int(os.getenv("MIRROR_CH_1_DST")),
    # int(os.getenv("MIRROR_CH_2_SRC")): int(os.getenv("MIRROR_CH_2_DST")),
}

# ==========================================
# BOT CONFIGURATION / CONFIGURACIÓN DE BOTS
# ==========================================
# Each entry is one bot account acting as a command node.
# Cada entrada es una cuenta de bot actuando como nodo de mando.
#
# Fields / Campos:
#   TOKEN:           Bot token (Discord Developer Portal) / Token del bot (Portal de Desarrolladores)
#   COMMAND_CHANNEL: Private channel where you type orders / Canal privado donde escribes órdenes
#   TARGET_CHANNEL:  Public channel where messages are broadcast / Canal público donde se emiten
#   COLOR:           Embed sidebar color / Color lateral del embed
#   TITLE:           Embed title visible to the audience / Título del embed visible para la audiencia
#
# To add more bots, copy the "BOT_A" block, rename it (BOT_B, BOT_C...) and add the
# matching variables to your .env file.
# Para añadir más bots, copia el bloque "BOT_A", renómbralo (BOT_B, BOT_C...) y añade
# las variables correspondientes a tu archivo .env.
BOT_CONFIG = {
    "BOT_A": {
        "TOKEN":           os.getenv("BOT_A_TOKEN"),
        "COMMAND_CHANNEL": int(os.getenv("BOT_A_COMMAND_CHANNEL")),  # Private / Privado
        "TARGET_CHANNEL":  int(os.getenv("BOT_A_TARGET_CHANNEL")),   # Public  / Público
        "COLOR":           discord.Color.dark_red(),
        "TITLE":           "📢 ANNOUNCEMENT",
    },
    # "BOT_B": {
    #     "TOKEN":           os.getenv("BOT_B_TOKEN"),
    #     "COMMAND_CHANNEL": int(os.getenv("BOT_B_COMMAND_CHANNEL")),
    #     "TARGET_CHANNEL":  int(os.getenv("BOT_B_TARGET_CHANNEL")),
    #     "COLOR":           discord.Color.dark_blue(),
    #     "TITLE":           "📋 UPDATE",
    # },
}

# Webhook name used for the mirror proxy / Nombre del webhook para el espejo
WEBHOOK_NAME = os.getenv("WEBHOOK_NAME", "Proxy-Mirror")

# ==========================================
# BOT FACTORY / FÁBRICA DE BOTS
# ==========================================
def create_bot_instance(node_name, config):
    intents = discord.Intents.default()
    intents.message_content = True
    intents.members = True
    bot = commands.Bot(command_prefix="!", intents=intents)

    @bot.event
    async def on_ready():
        print(f"🔹 Network node [{node_name}] active as / Nodo activo como: {bot.user}")

    @bot.event
    async def on_message(message):
        # Avoid loops: ignore bots and webhook proxies
        # Evitar bucles: ignorar bots y webhooks proxy
        if message.author.bot or message.webhook_id:
            return

        # ------------------------------------------------------------------
        # LOGIC 1: BROADCAST from private command channels
        # LÓGICA 1: EMISIÓN desde los canales de mando privados
        # ------------------------------------------------------------------
        if message.channel.id == config["COMMAND_CHANNEL"]:
            try:
                target_ch = await bot.fetch_channel(config["TARGET_CHANNEL"])
                embed = discord.Embed(
                    title=config["TITLE"],
                    description=message.content,
                    color=config["COLOR"]
                )
                embed.set_footer(text="[AUTONOMOUS BROADCAST — GHOST-NET CONNECTION]")
                await target_ch.send(embed=embed)
                await message.add_reaction("🛰️")
            except Exception as e:
                print(f"❌ Broadcast error [{node_name}] / Error en emisión [{node_name}]: {e}")
            return

        # ------------------------------------------------------------------
        # LOGIC 2: PASSIVE MIRROR (full server clone via webhook)
        # LÓGICA 2: ESPEJO PASIVO (clonación completa del servidor via webhook)
        # Only the first node in BOT_CONFIG handles mirroring.
        # Solo el primer nodo en BOT_CONFIG gestiona el espejo.
        # ------------------------------------------------------------------
        first_node = next(iter(BOT_CONFIG))
        if node_name == first_node and message.channel.id in MIRROR_MAP:
            try:
                bunker_ch = await bot.fetch_channel(MIRROR_MAP[message.channel.id])
                if bunker_ch:
                    webhooks = await bunker_ch.webhooks()
                    webhook = discord.utils.get(webhooks, name=WEBHOOK_NAME)
                    if not webhook:
                        webhook = await bunker_ch.create_webhook(name=WEBHOOK_NAME)

                    # Forward attachments (images, videos, files)
                    # Reenviar adjuntos (imágenes, vídeos, archivos)
                    files = []
                    if message.attachments:
                        for attachment in message.attachments:
                            files.append(await attachment.to_file())

                    # Send an exact clone of the user's message
                    # Enviar un clon exacto del mensaje del usuario
                    await webhook.send(
                        content=message.content,
                        username=message.author.display_name,
                        avatar_url=message.author.display_avatar.url,
                        files=files
                    )
            except Exception as e:
                print(f"❌ Mirror error / Error en espejo: {e}")

    return bot


# ==========================================
# PARALLEL LAUNCH / DESPLIEGUE EN PARALELO
# ==========================================
async def launch_network():
    tasks = []
    for node_name, config in BOT_CONFIG.items():
        # Skip nodes with missing tokens / Saltar nodos sin token configurado
        if not config["TOKEN"]:
            print(f"⚠️ Node [{node_name}] skipped — missing token / Token no configurado.")
            continue
        instance = create_bot_instance(node_name, config)
        tasks.append(instance.start(config["TOKEN"]))

    if tasks:
        await asyncio.gather(*tasks)
    else:
        print("❌ No valid tokens found. Check your .env file. / No se encontraron tokens válidos. Revisa tu .env.")


if __name__ == "__main__":
    try:
        asyncio.run(launch_network())
    except KeyboardInterrupt:
        print("Network safely shut down. / Red cerrada de forma segura.")
