import asyncio
import os
from contextlib import nullcontext
from time import sleep

import discord
from discord.ext import commands
import pandas as pd
import datetime
from datetime import datetime, timedelta
import requests
from dotenv import load_dotenv
import re

load_dotenv()
TOKEN = os.getenv('DISCORD_TOKEN')

intents = discord.Intents.default()
intents.message_content = True  # Required to read message contents


bot = commands.Bot(
    command_prefix='!',
    intents=intents,
    help_command=None
)

# --- DIAGNOSTIC CHECK ---
if not TOKEN:
    print("ERROR: Could not find 'DISCORD_TOKEN' in your .env file!")
    print("Make sure your .env file is in the EXACT same folder as bot.py.")
    print(f"Current working directory: {os.getcwd()}")
    exit(1)
else:
    print("Token found! Attempting to connect to Discord...")
# ------------------------

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user.name} (ID: {bot.user.id})')
    print('-----------------------------------------')

@bot.command(name='pushexcel')
async def push_excel(ctx):
    # Check if the user actually attached any files to the message
    if not ctx.message.attachments:
        await ctx.send("attach the excel nigga...")
        return

    # Grab the first attached file
    attachment = ctx.message.attachments[0]

    # Optional: Filter by file extension to ensure it is what you expect
    if not attachment.filename.endswith(('.xlsx', '.xls', '.csv')):
        await ctx.send("attach an excel nigga... (.xlsx, .xls, .csv)")
        return

    await ctx.send(f"lets see what a nigga can do...")

    # Download the file from Discord's servers using its direct URL
    response = requests.get(attachment.url)

    if response.status_code == 200:

        await ctx.send("ok bro.. replacing this..")
        await get_excel(ctx)
        sleep(2)
        # Save the file locally (overwriting 'data.xlsx' or keeping original name)
        local_filename = 'data.xlsx'
        with open(local_filename, 'wb') as f:
            f.write(response.content)

        await ctx.send(f"successfully downloaded and replaced `{local_filename}` (sent it to you in chat)")
    else:
        await ctx.send("failed to download the file from discord servers...")

@bot.command(name='getexcel')
async def get_excel(ctx):
    # Path to your local file (make sure it's in the same folder or use absolute path)
    file_path = 'data.xlsx'

    # Create the discord.File object
    excel_file = discord.File(file_path, filename='data.xlsx')

    # Send the file with an optional message
    await ctx.send(content='linked in excel:', file=excel_file)

@bot.command(name='log')
async def log(ctx, *, text: str):
    names_data = {
        "a": 0,
        "k": 0,
        "s": 0,
        "m": 0,
        "d": 0,
        "vk": 0
    }
    provided_names = set()

    for entry in text.split():
        match = re.fullmatch(r"(vk|a|k|s|m|d)(-?\d+)", entry)

        if not match:
            await ctx.send(f"Invalid score: `{entry}`. Example: `a7 vk13`")
            return

        name, score = match.groups()
        names_data[name] += int(score)
        provided_names.add(name)

    for name in names_data:
        if name not in provided_names:
            names_data[name] = 67

    try:
        append_to_excel(names_data, 'data.xlsx')
        await ctx.send("score logged")
    except Exception as e:
        await ctx.send(f"failed to save to excel: {e}")

def append_to_excel(names_data, file_path='data.xlsx'):
    # 1. Prepare your data row
    # Include a timestamp so you know when this entry was made
    new_row = {
        'Date': datetime.now().strftime('%Y-%m-%d'),
        'a': names_data.get('a', 0),
        'k': names_data.get('k', 0),
        's': names_data.get('s', 0),
        'm': names_data.get('m', 0),
        'd': names_data.get('d', 0),
        'vk': names_data.get('vk', 0)
    }
    print(new_row)
    # Convert the single row dictionary into a small DataFrame
    new_df = pd.DataFrame([new_row])

    # 2. Check if the file already exists
    if os.path.exists(file_path):
        # Read the existing data
        existing_df = pd.read_excel(file_path)

        # Append the new row to the end of the existing rows
        # ignore_index=True re-indexes the row numbers cleanly (0, 1, 2...)
        updated_df = pd.concat([existing_df, new_df])
    else:
        # If the file doesn't exist yet, this row becomes the first row
        updated_df = new_df

    # 3. Write everything back to the file
    # index=False prevents pandas from writing a messy row-number column into the Excel file
    updated_df.to_excel(file_path, index=False)
    print(f"Successfully appended new row to {file_path}!")

@bot.command(name='today')
async def today(ctx):
    arg = datetime.today().strftime("%Y-%m-%d")
    await ctx.invoke(day, date_input=arg)

@bot.command(name='yesterday')
async def yesterday(ctx):
    arg = (datetime.today() - timedelta(days=1)).strftime("%Y-%m-%d")
    await ctx.invoke(day, date_input=arg)

@bot.command(name='day')
async def day(ctx, date_input: str):
    try:
        target_date = datetime.strptime(date_input, "%Y-%m-%d").date()
    except ValueError:
        await ctx.send("Use the date format YYYY-MM-DD.")
        return

    df = pd.read_excel('data.xlsx')
    dates = pd.to_datetime(df['Date'], errors='coerce').dt.date
    matching_rows = df.loc[dates == target_date]

    print(target_date, datetime.today().strftime("%Y-%m-%d"))

    if matching_rows.empty and date_input == str(datetime.today().strftime("%Y-%m-%d")):
        await ctx.send(f"play your games for {date_input} @everyone.")
        return
    elif matching_rows.empty:
        await ctx.send(f"No data found for {date_input}.")
        return

    # Use the last matching row if the date appears multiple times
    lines = matching_rows.iloc[-1].to_string().splitlines()

    first_line = lines[0]
    remaining_lines = [line.replace(" ", "") for line in lines[1:]]

    def get_number(line):
        return float(re.search(r"-?\d+(?:\.\d+)?", line).group())

    remaining_lines.sort(key=get_number)

    output = "\n".join([first_line] + remaining_lines)
    await ctx.send(output)

@bot.command(name='month')
async def month(ctx, date_input: str = None):
    now = datetime.today()

    try:
        if date_input is None:
            year, selected_month = now.year, now.month
        elif "-" in date_input:
            year, selected_month = map(int, date_input.split("-"))
        else:
            year, selected_month = now.year, int(date_input)

        datetime(year, selected_month, 1)
    except ValueError:
        await ctx.send("Use a month like 9, 2026-9, or 2026-09.")
        return

    df = pd.read_excel('data.xlsx')
    dates = pd.to_datetime(df['Date'], errors='coerce')

    matching_rows = df.loc[
        (dates.dt.month == selected_month)
        & (dates.dt.year == year)
    ]

    if matching_rows.empty:
        await ctx.send(f"No data found for {year}-{selected_month:02d}.")
        return

    # Each column is a name; each row contains one day's scores
    scores = matching_rows.drop(columns=['Date']).apply(
        pd.to_numeric, errors='coerce'
    )

    # Rank each day: lowest score = 0 points, next = 1, etc.
    daily_points = scores.rank(axis=1, method='dense', ascending=True) - 1

    # Sum each person's points across all matching days
    total_points = daily_points.sum(axis=0, min_count=1).dropna()
    total_points = total_points.sort_values()

    lines = [f"{year}-{selected_month:02d}"]
    for name, points in total_points.items():
        lines.append(f"{name}{int(points)}")

    output = "\n".join(lines)
    await ctx.send(output)

@bot.command(name='goat')
async def goat(ctx):
    df = pd.read_excel('data.xlsx')
    dates = pd.to_datetime(df['Date'], errors='coerce')

    scores = df.drop(columns=['Date']).apply(
        pd.to_numeric, errors='coerce'
    )

    # Combine daily scores into monthly totals.
    # Year is included, so September 2025 and 2026 stay separate.
    monthly_totals = scores.groupby(
        dates.dt.to_period('M')
    ).sum(min_count=1)

    if monthly_totals.empty:
        await ctx.send("No data found.")
        return

    # Each month awards points based on its totals.
    monthly_points = monthly_totals.rank(
        axis=1, method='dense', ascending=True
    ) - 1

    # Add monthly points to get the overall ranking.
    total_points = monthly_points.sum(
        axis=0, min_count=1
    ).dropna().sort_values()

    lines = ["goat score:"]
    for name, points in total_points.items():
        lines.append(f"{name}{int(points)}")

    await ctx.send("\n".join(lines))


@bot.command(name='help')
async def help_command(ctx):
    embed = discord.Embed(
        title="Bot commands",
        description="Scores and ranking points: lower is better.",
        colour=discord.Colour.blue()
    )

    embed.add_field(
        name="!log <scores>",
        value=(
            "log the scores.\n"
            "names: a, k, s, m, d, vk. Omitted names get 67.\n"
            "example: `!log a7 k8 d5 s10 m11 vk13`"
        ),
        inline=False
    )

    embed.add_field(
        name="!today / !yesterday / !day <YYYY-MM-DD>",
        value=(
            "show todays score.\n"
            "Example: `!day 2026-10-11`\n"
        ),
        inline=False
    )

    embed.add_field(
        name="!month [month or year-month]",
        value=(
            "reveals the score for the month.\n"
            "Examples: `!month`, `!month 9`, `!month 2026-09`"
        ),
        inline=False
    )

    embed.add_field(
        name="!goat",
        value=(
            "reveals the goat of all time"
        ),
        inline=False
    )

    embed.add_field(
        name="!getexcel",
        value="download the currently saved Excel file.",
        inline=False
    )

    embed.add_field(
        name="!pushexcel",
        value=(
            "Attach an `.xlsx` file to this command to replace "
            "the saved data. Sends the previous file first.\n"
            "eta for fixing mistakes only!!!!"
        ),
        inline=False
    )

    embed.add_field(
        name="!help",
        value="Show this command guide.",
        inline=False
    )

    embed.set_footer(
        text="Ranking ties share points: scores 5, 5, 8 earn 0, 0, 1."
    )

    await ctx.send(embed=embed)


async def main():
    async with bot:
        print("Starting bot loop...")
        await bot.start(TOKEN)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as e:
        print(f"Caught exception: {e}")