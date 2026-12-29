ROUTES = ('stable', 'beta', 'updates')

def configure(options, guilds):
    sid = options['server_id'].strip()
    if options['live'] and not sid:
        raise ValueError('Copy the server ID from preview before enabling live mode.')
    matches = [g for g in guilds if str(g.id) == sid] if sid else [
        g for g in guilds if g.name == 'Alarmdotcom Home Assistant']
    if len(matches) != 1:
        raise ValueError('Set the exact server ID and check bot membership.')
    guild = matches[0]
    print('Server ID', guild.id)
    if guild.me.guild_permissions.administrator:
        raise ValueError('Remove Administrator permission from the bot.')
    if not options['live']:
        for ch in guild.text_channels:
            if ch.permissions_for(guild.me).view_channel:
                print('Visible channel', ascii(ch.name), ch.id)
    result = {}
    for route in ROUTES:
        value = options[route + '_channel'].strip().lstrip('#')
        choices = [c for c in guild.text_channels if
                   (str(c.id) == value if value.isdecimal() else c.name == value)]
        if len(choices) != 1:
            raise ValueError('Select a unique text channel for ' + route)
        ch = choices[0]
        perms = ch.permissions_for(guild.me)
        if not (perms.view_channel and perms.send_messages):
            raise ValueError('Check View Channels and Send Messages for ' + route)
        print(route, ascii(ch.name), ch.id)
        result[route] = ch.id
    return guild, result
