import re


def sources(options):
    repos = []
    for entry in options.get("repositories", "").split(","):
        repo = entry.strip()
        if not re.fullmatch(
            r"[A-Za-z0-9-]{1,39}/[A-Za-z0-9_.-]{1,100}", repo
        ) or repo.split("/")[1] in (".", ".."):
            raise ValueError(
                "Enter public repositories as owner/repo, separated by commas."
            )
        if repo.lower() not in repos:
            repos.append(repo.lower())
    if len(repos) > min(5, options["interval_minutes"] // 2):
        raise ValueError(
            "Use at most five repositories and allow at least two minutes per repository."
        )
    return repos


def check_app(options, identity):
    expected = options.get("application_id", "").strip()
    if expected and expected != str(identity):
        raise ValueError("Discord bot does not match the configured application ID.")


ROUTES = ("stable", "beta", "updates")


def configure(options, guilds):
    sid = options["server_id"].strip()
    if options["live"] and not sid:
        raise ValueError("Copy the server ID from preview before enabling live mode.")
    matches = [g for g in guilds if str(g.id) == sid] if sid else [g for g in guilds]
    if len(matches) != 1:
        raise ValueError("Set the exact server ID and check bot membership.")
    guild = matches[0]
    print("Server ID", guild.id)
    if guild.me.guild_permissions.administrator:
        raise ValueError("Remove Administrator permission from the bot.")
    if not options["live"]:
        for ch in guild.text_channels:
            if ch.permissions_for(guild.me).view_channel:
                print("Visible channel", ascii(ch.name), ch.id)
    result = {}
    for route in ROUTES:
        value = options[route + "_channel"].strip().lstrip("#")
        choices = [
            c
            for c in guild.text_channels
            if (str(c.id) == value if value.isdecimal() else c.name == value)
        ]
        if len(choices) != 1:
            raise ValueError("Select a unique text channel for " + route)
        ch = choices[0]
        perms = ch.permissions_for(guild.me)
        if not (perms.view_channel and perms.send_messages):
            raise ValueError("Check View Channels and Send Messages for " + route)
        print(route, ascii(ch.name), ch.id)
        result[route] = ch.id
    return guild, result
