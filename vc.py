import os
import discord
from discord.ext import commands, tasks

# ===== CONFIG =====
TOKEN = os.getenv("TOKEN")  # Token comes from hosting panel
OWNER_ID = 1381724563519569940  # <-- PUT YOUR DISCORD USER ID HERE

intents = discord.Intents.default()
intents.message_content = True
intents.voice_states = True
intents.guilds = True

bot = commands.Bot(command_prefix="!", intents=intents)

voice_connection = None

# ===== STATUS ROTATION (5 SECONDS) =====
statuses = [
    discord.Activity(type=discord.ActivityType.playing, name="Developed by Beni"),
    discord.Activity(type=discord.ActivityType.watching, name="Waiting on voice channel"),
    discord.Activity(type=discord.ActivityType.playing, name="Global On Top"),
    discord.Activity(type=discord.ActivityType.watching, name="Global Cheats"),
]

current_status = 0

@tasks.loop(seconds=5)
async def rotate_status():
    global current_status
    await bot.change_presence(activity=statuses[current_status])
    current_status = (current_status + 1) % len(statuses)

# ===== EVENTS =====

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")
    rotate_status.start()

@bot.event
async def on_voice_state_update(member, before, after):
    global voice_connection
    if member.id == bot.user.id and before.channel and not after.channel:
        try:
            voice_connection = await before.channel.connect()
        except:
            pass

# ===== COMMANDS =====

@bot.command()
async def join247(ctx):
    global voice_connection

    if ctx.author.id != OWNER_ID:
        await ctx.send("That is none of your business.")
        return

    if not ctx.author.voice:
        await ctx.send("Join a voice channel first boss.")
        return

    channel = ctx.author.voice.channel

    if voice_connection and voice_connection.is_connected():
        await ctx.send("Already staying boss 😎")
        return

    voice_connection = await channel.connect()
    await ctx.send("At your service boss 👑")


@bot.command()
async def leave247(ctx):
    global voice_connection

    if ctx.author.id != OWNER_ID:
        await ctx.send("That is none of your business.")
        return

    if voice_connection and voice_connection.is_connected():
        await voice_connection.disconnect()
        await ctx.send("Leaving the channel boss.")
    else:
        await ctx.send("I'm not connected boss.")

# ===== START BOT =====
bot.run(TOKEN)