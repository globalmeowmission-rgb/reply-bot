import os
import random
import discord
from discord.ext import commands
from dotenv import load_dotenv

from riddle_bank import riddles
from meme_bank import memes
from gif_bank import gifs

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")
TARGET_USER_ID = int(os.getenv("TARGET_USER_ID", "0"))

PREFIX = "!"

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix=PREFIX, intents=intents)

# activation toggle (in-memory)
activated = False

@bot.event
async def on_ready():
    print(f"🤖 Online as {bot.user} (id: {bot.user.id})")

# moderators only can toggle
@bot.command()
@commands.has_permissions(manage_messages=True)
async def toggle(ctx):
    global activated
    activated = not activated
    state = "ON ✅" if activated else "OFF ⛔"
    await ctx.send(f"Auto-reply to target user is now **{state}**.")

@toggle.error
async def toggle_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("🚫 Only moderators can use this command!")

@bot.event
async def on_message(message: discord.Message):
    global activated
    if message.author.bot:
        return

    # reply immediately to the target user when activated
    if activated and message.author.id == TARGET_USER_ID:
        kind = random.choice(["riddle", "gif", "meme"])
        if kind == "riddle":
            content = random.choice(riddles)
        elif kind == "gif":
            content = random.choice(gifs)
        else:
            content = random.choice(memes)

        await message.reply(content)  # threaded reply

    await bot.process_commands(message)

bot.run(TOKEN)
