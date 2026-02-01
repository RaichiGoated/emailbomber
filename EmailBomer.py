import smtplib
from email.message import EmailMessage
import discord
from discord.ext import commands
from discord import app_commands
from discord.ext import tasks
import aiohttp
import logging
import json
import os
import io
import re
import asyncio, aiohttp
import random, chat_exporter, uuid

import zipfile
import logging

from datetime import datetime, UTC, timedelta, timezone
from zoneinfo import ZoneInfo

from bs4 import BeautifulSoup

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import typing
from typing import Optional, Tuple, Dict, Set
from contextlib import suppress

from PIL import Image
import qrcode
from qrcode.constants import ERROR_CORRECT_H

from pathlib import Path


intents = discord.Intents.default()
intents.messages = True
intents.guilds = True
intents.members = True


class ViewPersistence(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="$", intents=discord.Intents.all(), description="Ninja Swap Bot: Exchange")

    async def setup_hook(self):
       
        pass


client = ViewPersistence()
bot = client

FILE_NAME = "Saving.json"

def save_user_data(user_id: int, data: dict):
    if os.path.exists(FILE_NAME):
        with open(FILE_NAME, "r") as f:
            content = json.load(f)
    else:
        content = {}

    content[str(user_id)] = data

    with open(FILE_NAME, "w") as f:
        json.dump(content, f, indent=4)

def load_user_data(user_id: int):
    if not os.path.exists(FILE_NAME):
        return None

    with open(FILE_NAME, "r") as f:
        data = json.load(f)

    return data.get(str(user_id))


@bot.tree.command(name="send_email", description="Sends a test email")
@app_commands.describe(to="Recipient email address", from_addr="Sender email address", password="Sender email password ", subject="Email subject", body="Email body")
async def ask_button(interaction: discord.Interaction, to: str, from_addr: str, password: str, subject: str, body: str):
    save_user_data(
        interaction.user.id,
        {
            "to": to,
            "from_addr": from_addr,
            "password": password,
            "subject": subject,
            "body": body,
            "sending_how_many": 0
        }
    )
    await interaction.response.send_message("Click the button below to configure how many times to send that email.", view=Button(), ephemeral=True)

class Button(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="How many times send?", style=discord.ButtonStyle.primary, custom_id="send_email_button")
    async def email_buttonasijdijw(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(Modalview())

class Modalview(discord.ui.Modal, title="Email Bomber Configuration"):
    times = discord.ui.TextInput(label="Number of times to send the email", placeholder="Enter a number", default="1")

    async def on_submit(self, interaction: discord.Interaction):
        times = int(self.times.value)
        if times is None:
            await interaction.response.send_message("You must specify the number of times to send the email.", ephemeral=True)
            return
        if times > 5:
            await interaction.response.send_message("You can only send the email up to 5 times at once.", ephemeral=True)
            return

        data = load_user_data(interaction.user.id)

        if data is None:
            return  

        data["sending_how_many"] = times   # or your variable

        save_user_data(interaction.user.id, data)

        saved = load_user_data(interaction.user.id)

        if saved:
            to = saved["to"]
            from_addr = saved["from_addr"]
            password = saved["password"]
            subject = saved["subject"]
            body = saved["body"]
            times2 = saved["sending_how_many"]

        


        await interaction.response.send_message(f"please confirm sending the email {times2} times. \n\nInfos:\nTo: {to}\nFrom: {from_addr}\nSubject: {subject}", view=confirmbuttonsend(), ephemeral=True)


class confirmbuttonsend(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Confirm Email Send", style=discord.ButtonStyle.success, custom_id="confirm_email_send")
    async def email_buttonasijdijw(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message("Sending emails...")
        saved = load_user_data(interaction.user.id)

        if saved:
            to = saved["to"]
            from_addr = saved["from_addr"]
            password = saved["password"]
            subject = saved["subject"]
            body = saved["body"]
            times = saved["sending_how_many"]

        for _ in range(times):
            msg = EmailMessage()
            msg["Subject"] = subject
            msg["From"] = from_addr
            msg["To"] = to
            msg.set_content(body)

            smtp_server = "smtp.gmail.com"
            smtp_port = 587

            with smtplib.SMTP(smtp_server, smtp_port) as server:
                server.starttls()
                server.login(from_addr, password)
                server.send_message(msg)
            
            
            await asyncio.sleep(0.01)

        await interaction.followup.send("Email(s) sent!")

@bot.event
async def on_ready():
   

    try:
        await asyncio.sleep(0.5)
        synced = await bot.tree.sync()
        print(f"synced {len(synced)} command(s)")
        print("-----------------------------")
    except Exception as e:
        print("Error: ", e)

   
    print("Bot is ready.")



client.run(BOT_TOKEN)
