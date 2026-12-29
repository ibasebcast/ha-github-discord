import json
import logging
import sqlite3
from pathlib import Path

import aiohttp
import discord
from discord.ext import tasks

from feeds import deliver, events
from settings import check_app, configure, sources


def load_options():
    return json.loads(Path("/data/options.json").read_text())


options = load_options()
try:
    REPOS = sources(options)
except ValueError as exc:
    raise SystemExit(str(exc)) from None

live = options["live"]
guild = None
channels = {}
db = sqlite3.connect("/data/live.db" if live else "/data/preview.db")
intents = discord.Intents.none()
intents.guilds = True
client = discord.Client(
    intents=intents, allowed_mentions=discord.AllowedMentions.none()
)
tree = discord.app_commands.CommandTree(client)


@tree.command(name="support", description="Find the right support and reporting links")
async def support(interaction: discord.Interaction):
    await interaction.response.send_message(
        "Include the affected version, expected result and steps to reproduce. "
        "Remove private information, credentials and tokens before posting.\n"
        + "\n".join(f"<https://github.com/{repo}/issues>" for repo in REPOS),
        ephemeral=True,
    )


@tree.command(name="releases", description="View stable and beta release notes")
async def releases(interaction: discord.Interaction):
    await interaction.response.send_message(
        "\n".join(f"<https://github.com/{repo}/releases>" for repo in REPOS),
        ephemeral=True,
    )


def destination(route):
    channel = client.get_channel(channels[route])
    if not isinstance(channel, discord.TextChannel) or channel.guild.id != guild.id:
        raise ValueError("Check server and text channel IDs")
    perms = channel.permissions_for(channel.guild.me)
    if not (perms.view_channel and perms.send_messages) or perms.administrator:
        raise ValueError("Check bot permissions. Administrator must be off.")
    return channel


async def send(route, message):
    if live:
        await destination(route).send(message)
    else:
        print("Preview", route, message, flush=True)


@tasks.loop(minutes=options["interval_minutes"])
async def poll():
    if not client.is_ready():
        return
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=20)) as http:
        for repo in REPOS:
            for feed in ("releases", "issues"):
                source = f"{repo}/{feed}"
                baseline = source + (
                    "/separate"
                    if feed == "releases" and not options.get("mirror_releases")
                    else ""
                )
                params = {"per_page": "100"}
                if feed == "issues":
                    params.update(state="all", sort="updated", direction="desc")
                try:
                    async with http.get(
                        "https://api.github.com/repos/" + source, params=params
                    ) as r:
                        r.raise_for_status()
                        rows = list(
                            events(
                                repo,
                                feed,
                                await r.json(),
                                options.get("mirror_releases", False),
                            )
                        )
                    await deliver(db, baseline, rows, send)
                    print("Checked", source, len(rows), flush=True)
                except Exception as exc:
                    logging.error("%s failed (%s)", source, type(exc).__name__)


@client.event
async def on_ready():
    global guild, channels
    if poll.is_running():
        return
    try:
        check_app(options, client.user.id)
        guild, channels = configure(options, client.guilds)
        if live:
            tree.copy_global_to(guild=guild)
            await tree.sync(guild=guild)
    except ValueError as exc:
        print(exc)
        await client.close()
        return
    except Exception as exc:
        print("Setup failed", type(exc).__name__)
        await client.close()
        return
    print("Live" if live else "Preview only")
    poll.start()


if __name__ == "__main__":
    token = options.pop("bot_token").strip()
    if not token:
        raise SystemExit("Set the Discord bot token in Configuration.")
    try:
        client.run(token)
    except discord.LoginFailure:
        raise SystemExit(
            "Discord rejected the bot token. Check Configuration."
        ) from None
