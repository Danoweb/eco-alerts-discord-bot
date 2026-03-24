# eco-alerts-discord-bot
A bot to create alerts based on chat messages from the DiscordLink Eco mod.


Queendom of Kate — Eco Request Bot
====================================
Watches the eco-chat Discord channel for messages from the Eco bridge bot
(KateAndPhilEcoBot) that contain @@. Parses the player name and request
from the message, then forwards a formatted version to the #requests channel.

The #requests channel should be set to:
  - Members CAN add reactions (for ✅ to mark complete)
  - Members CANNOT send messages (read-only + reactions only)

Setup:
  1. pip install discord.py
  2. Create a Discord bot at https://discord.com/developers/applications
  3. Give it permissions: Read Messages, Send Messages, Add Reactions, Read Message History
  4. Under Bot settings enable: MESSAGE CONTENT INTENT
  5. Invite bot to your server with those permissions
  6. Fill in the CONFIG section below
  7. Run: main.py
