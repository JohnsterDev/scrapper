"""
Telegram Userbot Forwarder
==========================
Lê configurações via variáveis de ambiente (ideal para Railway/VPS).

Variáveis necessárias:
    API_ID         — número inteiro
    API_HASH       — string
    SESSION_STRING — string gerada pelo Telethon
"""

import asyncio
import logging
import re
import os
from telethon import TelegramClient, events
from telethon.sessions import StringSession

# ─────────────────────────────────────────────
#  CONFIG — lida via variáveis de ambiente
# ─────────────────────────────────────────────
API_ID         = int(os.environ["API_ID"])
API_HASH       = os.environ["API_HASH"]
SESSION_STRING = os.environ["SESSION_STRING"]

SOURCE = -1002501497662    # ID do grupo de origem
DEST   = -1003837156458    # ID do grupo destino

YOUR_BOT_LINK      = "https://t.me/rayzinhachan_bot?start=start"
YOUR_BOT_LINK_TEXT = "✨ CLIQUE AQUI ✨"

CUSTOM_PREFIX      = ""
KEEP_ORIGINAL_TEXT = True
# ─────────────────────────────────────────────

logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

client = TelegramClient(StringSession(SESSION_STRING), API_ID, API_HASH)


def strip_links(text: str) -> str:
    text = re.sub(r'\[([^\]]+)\]\(https?://\S+\)', r'\1', text)
    text = re.sub(r'https?://\S+', '', text)
    text = re.sub(r'\n{3,}', '\n\n', text).strip()
    return text


def build_final_text(original: str | None) -> str:
    parts = []
    if CUSTOM_PREFIX:
        parts.append(CUSTOM_PREFIX)
    if KEEP_ORIGINAL_TEXT and original:
        clean = strip_links(original)
        if clean:
            parts.append(clean)
    if YOUR_BOT_LINK:
        parts.append(f"[{YOUR_BOT_LINK_TEXT}]({YOUR_BOT_LINK})")
    return "\n\n".join(parts)


async def send_message(msg):
    original_text = msg.message or None
    final_text = build_final_text(original_text)

    if msg.media:
        await client.send_file(
            DEST,
            file=msg.media,
            caption=final_text or None,
            parse_mode="md",
        )
    elif msg.message:
        await client.send_message(
            DEST,
            final_text,
            parse_mode="md",
            link_preview=False,
        )
    else:
        logger.info("Tipo de mensagem não suportado — ignorando.")


async def test_last_message():
    logger.info("🔍 Buscando última mensagem para teste...")
    async for msg in client.iter_messages(SOURCE, limit=1):
        await send_message(msg)
        logger.info("✅ Mensagem de teste enviada!")


@client.on(events.NewMessage(chats=SOURCE))
async def handler(event):
    msg = event.message
    logger.info(f"Nova mensagem recebida — ID {msg.id}")
    try:
        await send_message(msg)
    except Exception as e:
        logger.error(f"Erro ao repostar: {e}")


async def main():
    await client.start()
    me = await client.get_me()
    logger.info(f"Logado como: {me.first_name} (@{me.username})")
    logger.info(f"Monitorando: {SOURCE}  →  Destino: {DEST}")
    await test_last_message()
    await client.run_until_disconnected()


if __name__ == "__main__":
    asyncio.run(main())
