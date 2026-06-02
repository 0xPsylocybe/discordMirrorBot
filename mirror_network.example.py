import asyncio
import os
import discord
from discord.ext import commands
from dotenv import load_dotenv

# EN: Load environment variables from the .env file
# ES: Cargar las variables de entorno desde el archivo .env
load_dotenv()

# ==========================================
# MIRROR MAP / MAPA DE ESPEJO
# ==========================================
# EN: Maps source channel IDs to their mirror destination channel IDs (source_id: destination_id).
# ES: Mapea IDs de canales fuente a sus IDs de canal destino espejo (id_fuente: id_destino).
#
# EN: Add as many pairs as you need. Each pair requires two variables in your .env file.
# ES: Añade tantos pares como necesites. Cada par requiere dos variables en tu archivo .env.
MIRROR_MAP = {
    int(os.getenv("MIRROR_CH_1_SRC")): int(os.getenv("MIRROR_CH_1_DST")),
    # int(os.getenv("MIRROR_CH_2_SRC")): int(os.getenv("MIRROR_CH_2_DST")),
}

# ==========================================
# BOT CONFIGURATION / CONFIGURACIÓN DE BOTS
# ==========================================
# EN: Each entry is one bot account acting as a command node.
# ES: Cada entrada es una cuenta de bot actuando como nodo de mando.
#
# EN: Fields:
#   TOKEN:           Bot token (Discord Developer Portal)
#   COMMAND_CHANNEL: Private channel where you type orders
#   TARGET_CHANNEL:  Public channel where messages are broadcast
#   COLOR:           Embed sidebar color
#   TITLE:           Embed title visible to the audience
# ES: Campos:
#   TOKEN:           Token del bot (Portal de Desarrolladores de Discord)
#   COMMAND_CHANNEL: Canal privado donde escribes las órdenes
#   TARGET_CHANNEL:  Canal público donde se emiten los mensajes
#   COLOR:           Color lateral del embed
#   TITLE:           Título del embed visible para la audiencia
#
# EN: To add more bots, copy the "BOT_A" block, rename it (BOT_B, BOT_C...) and add the
#     matching variables to your .env file.
# ES: Para añadir más bots, copia el bloque "BOT_A", renómbralo (BOT_B, BOT_C...) y añade
#     las variables correspondientes a tu archivo .env.
BOT_CONFIG = {
    "BOT_A": {
        "TOKEN":           os.getenv("BOT_A_TOKEN"),
        # EN: Private command channel where orders are typed
        # ES: Canal privado de mando donde se escriben las órdenes
        "COMMAND_CHANNEL": int(os.getenv("BOT_A_COMMAND_CHANNEL")),
        # EN: Public channel where messages are broadcast
        # ES: Canal público destino donde se emiten los mensajes
        "TARGET_CHANNEL":  int(os.getenv("BOT_A_TARGET_CHANNEL")),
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

# EN: Name used for the webhook proxy created in mirror destination channels
# ES: Nombre del webhook proxy creado en los canales destino del espejo
WEBHOOK_NAME = os.getenv("WEBHOOK_NAME", "Proxy-Mirror")


# ==========================================
# BOT FACTORY / FÁBRICA DE BOTS
# ==========================================
def create_bot_instance(node_name, config):
    """
    EN: Creates and configures a bot instance for the given network node.
        Attaches on_ready and on_message event handlers, including broadcast
        logic (from private command channel) and passive mirror logic (via webhook).
    ES: Crea y configura una instancia de bot para el nodo de red indicado.
        Adjunta manejadores de eventos on_ready y on_message, incluyendo la
        lógica de emisión (desde el canal de mando privado) y la lógica de
        espejo pasivo (via webhook).
    """
    intents = discord.Intents.default()
    intents.message_content = True
    intents.members = True
    bot = commands.Bot(command_prefix="!", intents=intents)

    @bot.event
    async def on_ready():
        # EN: Log which node is active and under which Discord user it is running
        # ES: Registrar qué nodo está activo y bajo qué usuario de Discord está corriendo
        print(f"🔹 Network node [{node_name}] active as: {bot.user}")

    @bot.event
    async def on_message(message):
        # EN: Avoid infinite loops — ignore messages from bots and webhook proxies
        # ES: Evitar bucles infinitos — ignorar mensajes de bots y webhooks proxy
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
                # EN: Log broadcast errors without crashing the bot
                # ES: Registrar errores de emisión sin detener el bot
                print(f"❌ Broadcast error [{node_name}]: {e}")
            # EN: Stop here — the command node has finished its job
            # ES: Detenerse aquí — el nodo de mando ya terminó su trabajo
            return

        # ------------------------------------------------------------------
        # LOGIC 2: PASSIVE MIRROR (full server clone via webhook)
        # LÓGICA 2: ESPEJO PASIVO (clonación completa del servidor via webhook)
        # EN: Only the first node in BOT_CONFIG handles mirroring to avoid duplicate messages
        # ES: Solo el primer nodo en BOT_CONFIG gestiona el espejo para evitar mensajes duplicados
        # ------------------------------------------------------------------
        first_node = next(iter(BOT_CONFIG))
        if node_name == first_node and message.channel.id in MIRROR_MAP:
            try:
                bunker_ch = await bot.fetch_channel(MIRROR_MAP[message.channel.id])
                if bunker_ch:
                    # EN: Get or create the proxy webhook in the destination channel
                    # ES: Obtener o crear el webhook proxy en el canal destino
                    webhooks = await bunker_ch.webhooks()
                    webhook = discord.utils.get(webhooks, name=WEBHOOK_NAME)
                    if not webhook:
                        webhook = await bunker_ch.create_webhook(name=WEBHOOK_NAME)

                    # EN: Forward attachments (images, videos, files) along with the message
                    # ES: Reenviar adjuntos (imágenes, vídeos, archivos) junto con el mensaje
                    files = []
                    if message.attachments:
                        for attachment in message.attachments:
                            files.append(await attachment.to_file())

                    # EN: Send an exact clone of the user's message using their avatar and display name
                    # ES: Enviar un clon exacto del mensaje del usuario usando su avatar y nombre visible
                    await webhook.send(
                        content=message.content,
                        username=message.author.display_name,
                        avatar_url=message.author.display_avatar.url,
                        files=files
                    )
            except Exception as e:
                # EN: Log mirror errors without crashing the bot
                # ES: Registrar errores de espejo sin detener el bot
                print(f"❌ Mirror error: {e}")

    return bot


# ==========================================
# PARALLEL LAUNCH / DESPLIEGUE EN PARALELO
# ==========================================
async def launch_network():
    """
    EN: Iterates over BOT_CONFIG, creates a bot instance for each configured node
        that has a valid token, and launches all of them concurrently using asyncio.gather.
        Nodes with missing or empty tokens are skipped with a warning.
    ES: Itera sobre BOT_CONFIG, crea una instancia de bot para cada nodo configurado
        que tenga un token válido, y los lanza todos de forma concurrente usando asyncio.gather.
        Los nodos sin token configurado o con token vacío se omiten con una advertencia.
    """
    tasks = []
    for node_name, config in BOT_CONFIG.items():
        # EN: Skip nodes with missing or empty tokens
        # ES: Saltar nodos sin token configurado o con token vacío
        if not config["TOKEN"]:
            print(f"⚠️ Node [{node_name}] skipped — missing token. Check your .env file.")
            continue
        instance = create_bot_instance(node_name, config)
        tasks.append(instance.start(config["TOKEN"]))

    if tasks:
        await asyncio.gather(*tasks)
    else:
        # EN: No valid tokens found — nothing to launch
        # ES: No se encontraron tokens válidos — nada que lanzar
        print("❌ No valid tokens found. Check your .env file.")


if __name__ == "__main__":
    try:
        asyncio.run(launch_network())
    except KeyboardInterrupt:
        # EN: Clean shutdown on Ctrl+C
        # ES: Cierre limpio al pulsar Ctrl+C
        print("Network safely shut down.")
