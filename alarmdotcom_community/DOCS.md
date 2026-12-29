# Set up GitHub to Discord

## 1. Connect your bot

Create a dedicated app in the [Discord Developer Portal](https://discord.com/developers/applications) or use your existing dedicated bot. Install it on your server with the bot and applications.commands scopes. Grant View Channels and Send Messages for the intended text channels. Restrict other channels through Discord permissions. Leave Administrator and privileged intents off.

Enter the bot token only in the Home Assistant app configuration. Protect backups and keep credentials out of issues, screenshots and repository files. A token reset invalidates the previous value. The optional application ID checks that you supplied the intended bot token.

## 2. Choose repositories and channels

In Configuration enter one to five comma-separated public GitHub repositories as owner/repo. For example, to follow the two Alarm.com projects enter:

```text
pyalarmdotcom/alarmdotcom, ibasebcast/ha-alarmdotcom
```

Enable **Combine mirrored releases** for that pair. For independent projects leave it off. A mirrored release is announced once per channel type and tag, ignoring an initial v before digits. The first repository seen supplies the link. Changing this setting can establish a new silent baseline.

Choose text channel names or numeric IDs. The defaults are announcements, beta-testing and github-updates. You can use the same channel for all three. The interval is 5–60 minutes, with at least two minutes per repository to limit unauthenticated GitHub requests. Other clients sharing your IP can also consume the rate limit.

## 3. Preview, then go live

Leave live posting off. Start the app. Preview can discover the server if your bot belongs to exactly one server. Otherwise enter the numeric server ID. Check the app log for the server and visible channels. Logs contain channel names and IDs, so redact them before sharing. Correct missing channels or permissions and restart if needed.

Enter the verified server ID, preferably use channel IDs, enable live posting, save and restart. Enable Start on boot. Try /support and /releases in Discord. Live startup syncs this dedicated application's server command list, replacing other server commands for the same application. Stop the app to pause delivery. Commands can remain listed when offline.

## Delivery limits

Each mode has separate persistent history. First check per feed records existing items silently. Subsequent checks consider up to 100 recent items per feed. Rapid updates may be combined or missed. A crash between delivery and recording can repeat a message. Draft releases are excluded. GitHub pre-releases and tags ending in b followed by digits use the beta channel. Supported tags start with a letter, digit or underscore, followed by letters, digits, underscores, dots, slashes, plus signs or hyphens, up to 121 characters.

## Upgrading from 1.0.0

Stop the old instance before installing from another source. Set repositories explicitly using the example above and enable mirrored releases for the original behavior. Check the server ID and preview before enabling live mode. Local and repository installs may have separate settings and history. The original internal slug is retained. The bot never requires access to alarm devices.
