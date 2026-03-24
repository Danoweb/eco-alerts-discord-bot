import discord
import re
import logging
from datetime import datetime

# ── CONFIG ────────────────────────────────────────────────────────────────────
BOT_TOKEN        = ""

# Exact display name of the Eco bridge bot in Discord
ECO_BRIDGE_BOT   = "KateAndPhilEcoBot"

# Channel name the bridge posts into
ECO_CHAT_CHANNEL = "🦌▌eco-chat🦌"

# Channel name to post requests into (read-only for members, reactions only)
REQUESTS_CHANNEL = "🦌▌eco-requests🦌"

# Trigger prefix players type in-game
TRIGGER          = "!!"
# ─────────────────────────────────────────────────────────────────────────────

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
log = logging.getLogger("EcoRequestBot")

intents = discord.Intents.default()
intents.message_content = True

client = discord.Client(intents=intents)


def parse_eco_message(content: str):
    """
    Parse a KateAndPhilEcoBot message for @@ requests.

    Bridge message format (multiple lines per bot post):
        9:26 PM Phil: @@ I need 16 iron pipes
        9:27 PM Stampy: regular chat, ignored

    Also handles the alert syntax:
        9:26 PM Phil: @@ alert Stampy I need 16 iron pipes
        -> player=Phil, request="I need 16 iron pipes"

    Returns list of (player_name, request_text) tuples.
    """
    results = []

    for line in content.strip().split("\n"):
        line = line.strip()
        log.debug(f"Processing line: {line}")
        if TRIGGER not in line:
            continue

        # Match: optional "HH:MM AM/PM " then "PlayerName: message"
        match = re.match(
            r"(?:\d{1,2}:\d{2}\s*(?:AM|PM)\s+)?([A-Za-z0-9_]+)\s*:\s*(.*)",
            line,
            re.IGNORECASE
        )

        if match:
            player_name  = match.group(1).strip()
            full_message = match.group(2).strip()
        else:
            player_name  = "Unknown"
            full_message = line

        # Get everything after the @@ trigger
        idx = full_message.find(TRIGGER)
        if idx == -1:
            continue
        request_text = full_message[idx + len(TRIGGER):].strip()

        # Strip optional "alert TargetName" prefix, keep the rest
        alert_match = re.match(r"alert\s+\S+\s+(.*)", request_text, re.IGNORECASE)
        if alert_match:
            request_text = alert_match.group(1).strip()

        if request_text:
            results.append((player_name, request_text))

    return results


def build_embed(player_name: str, request_text: str) -> discord.Embed:
    embed = discord.Embed(
        description=f"**{request_text}**",
        color=0xC9847A,
        timestamp=datetime.utcnow()
    )
    embed.set_author(name=f"📦 Request from {player_name}")
    embed.set_footer(text="✅ React when fulfilled  ·  ❌ React to cancel")
    return embed


@client.event
async def on_ready():
    log.info(f"Bot online: {client.user}")
    log.info(f"Watching : #{ECO_CHAT_CHANNEL} for messages from {ECO_BRIDGE_BOT}")
    log.info(f"Posting to: #{REQUESTS_CHANNEL}")
    log.info(f"Trigger   : {TRIGGER}")


@client.event
async def on_message(message: discord.Message):
    # Only care about the bridge bot
    # if message.author.name != ECO_BRIDGE_BOT:
    #     return

    # Only in the eco-chat channel
    if message.channel.name != ECO_CHAT_CHANNEL:
        return

    # Quick bail if trigger isn't present
    if TRIGGER not in message.content:
        return

    log.info("Trigger found — parsing message")
    requests = parse_eco_message(message.content)

    if not requests:
        log.info("No valid requests parsed")
        return

    req_channel = discord.utils.get(message.guild.channels, name=REQUESTS_CHANNEL)
    if not req_channel:
        log.error(f"Channel #{REQUESTS_CHANNEL} not found — check config")
        return

    for player_name, request_text in requests:
        log.info(f"Request: [{player_name}] {request_text}")
        try:
            posted = await req_channel.send(embed=build_embed(player_name, request_text))
            await posted.add_reaction("✅")
            await posted.add_reaction("❌")
        except discord.Forbidden:
            log.error(f"Missing permissions in #{REQUESTS_CHANNEL}")
        except discord.HTTPException as e:
            log.error(f"HTTP error posting request: {e}")


client.run(BOT_TOKEN)