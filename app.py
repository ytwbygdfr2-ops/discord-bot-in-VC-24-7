import os
import time
import asyncio
import discord
from discord.ext import commands
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Setup bot intents
intents = discord.Intents.default()
intents.message_content = True
intents.voice_states = True

bot = commands.Bot(command_prefix="!", intents=intents)

# ==================== CONFIGURATION ====================
# Server A: The Voice Channel where the bot sits
VOICE_CHANNEL_ID = 123456789101112  

# Server B: The Text Channel where status messages are sent
NOTIFICATION_TEXT_CHANNEL_ID = 123456789101112  

BOT_TOKEN = os.getenv("BOT_TOKEN")
# =======================================================

is_initial_startup = True
last_reconnect_message_time = 0  # Timestamp of the last sent notification
COOLDOWN_24_HOURS = 86400  # 24 hours in seconds


def can_send_reconnect_message() -> bool:
    """Checks if 24 hours have passed since the last reconnect notification."""
    global last_reconnect_message_time
    current_time = time.time()
    if current_time - last_reconnect_message_time >= COOLDOWN_24_HOURS:
        last_reconnect_message_time = current_time
        return True
    return False


async def keep_in_voice():
    """Background task to keep the bot in Server A's VC and send updates to Server B."""
    global is_initial_startup
    await bot.wait_until_ready()

    vc_channel = bot.get_channel(VOICE_CHANNEL_ID)
    text_channel = bot.get_channel(NOTIFICATION_TEXT_CHANNEL_ID)

    if not vc_channel:
        print(f"Error: Could not find Voice Channel (ID: {VOICE_CHANNEL_ID})")
        return

    while not bot.is_closed():
        try:
            if not bot.voice_clients:
                await vc_channel.connect(reconnect=True, self_deaf=True)
                print(f"[CONSOLE] Connected to voice channel: {vc_channel.name}")

                if text_channel:
                    if is_initial_startup:
                        await text_channel.send(f"Bot has connected to the Voice Channel in **{vc_channel.guild.name}** from startup!")
                        is_initial_startup = False
                    elif can_send_reconnect_message():
                        await text_channel.send(f"Bot has reconnected back to the Voice Channel in **{vc_channel.guild.name}**!")
            else:
                vc = bot.voice_clients[0]
                if vc.channel.id != VOICE_CHANNEL_ID:
                    await vc.move_to(vc_channel)

        except Exception as e:
            print(f"Voice loop error: {e}")

        await asyncio.sleep(10)


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user.name}")
    bot.loop.create_task(keep_in_voice())


@bot.event
async def on_voice_state_update(member, before, after):
    """Handles bot reconnection, custom console logs, and user activity."""
    global is_initial_startup
    
    vc_channel = bot.get_channel(VOICE_CHANNEL_ID)
    text_channel = bot.get_channel(NOTIFICATION_TEXT_CHANNEL_ID)
    if not vc_channel:
        return

    # -------------------------------------------------------------
    # 1. BOT'S OWN VOICE STATE (Console Logging, Text Alerts & Reconnecting)
    # -------------------------------------------------------------
    if member.id == bot.user.id:
        
        # Bot was disconnected completely
        if after.channel is None:
            mover = "a user"
            try:
                await asyncio.sleep(0.5)
                async for entry in vc_channel.guild.audit_logs(limit=3, action=discord.AuditLogAction.member_disconnect):
                    if entry.target.id == bot.user.id:
                        mover = f"{entry.user.name} ({entry.user.id})"
                        break
            except Exception:
                pass

            print(f"[CONSOLE] Bot was disconnected from VC by {mover}.")
            
            # Send text notification
            if text_channel:
                await text_channel.send("# Bot was disconnected from VC by a user.")

            # Reconnect
            try:
                await vc_channel.connect(reconnect=True, self_deaf=True)
                if text_channel and not is_initial_startup and can_send_reconnect_message():
                    await text_channel.send(f"Bot has reconnected back to the Voice Channel in **{vc_channel.guild.name}**!")
            except Exception as e:
                print(f"Instant reconnect error: {e}")

        # Bot was moved to a different voice channel
        elif after.channel.id != VOICE_CHANNEL_ID:
            mover = "a user"
            try:
                await asyncio.sleep(0.5)
                async for entry in vc_channel.guild.audit_logs(limit=3, action=discord.AuditLogAction.member_move):
                    mover = f"{entry.user.name} ({entry.user.id})"
                    break
            except Exception:
                pass

            print(f"[CONSOLE] Bot was moved to '{after.channel.name}' by {mover}. Moving back...")

            # Send text notification
            if text_channel:
                await text_channel.send("# The bot was moved")

            vc = bot.voice_clients[0] if bot.voice_clients else None
            if vc:
                await vc.move_to(vc_channel)
        return

    # -------------------------------------------------------------
    # 2. OTHER USERS' VOICE STATE (Text Channel Notifications)
    # -------------------------------------------------------------
    if text_channel:
        # User joined the main VC channel from being disconnected or from another VC
        if (before.channel is None or before.channel.id != VOICE_CHANNEL_ID) and (after.channel and after.channel.id == VOICE_CHANNEL_ID):
            await text_channel.send(f"**{member.display_name}** has joined the Voice Channel in **{vc_channel.guild.name}**.")

        # User disconnected from the main VC channel
        elif before.channel and before.channel.id == VOICE_CHANNEL_ID and after.channel is None:
            await text_channel.send(f"**{member.display_name}** has disconnected from the Voice Channel in **{vc_channel.guild.name}**.")

        # User moved from the main VC to another VC channel
        elif before.channel and before.channel.id == VOICE_CHANNEL_ID and after.channel and after.channel.id != VOICE_CHANNEL_ID:
            await text_channel.send(f"**{member.display_name}** was moved to **{after.channel.name}** in **{vc_channel.guild.name}**.")


if __name__ == "__main__":
    if not BOT_TOKEN:
        print("Error: BOT_TOKEN environment variable is missing.")
    else:
        bot.run(BOT_TOKEN)
