# Alarmdotcom HA Community 1.0.0

For the dedicated Alarmdotcom HA Community Discord application (1587302483221553265). No Home Assistant API, camera or alarm access is requested. Requires outbound HTTPS and Discord Gateway connectivity. Supported platforms are amd64 and aarch64.

## Local installation

1. Extract the ZIP. Copy the entire alarmdotcom_community folder into the Home Assistant /addons directory, so /addons/alarmdotcom_community/config.yaml exists. Do not place it in custom_components. The root repository.yaml is only for hosting as a repository.
2. In Settings → Apps, open the app store, check for updates and refresh. Find Alarmdotcom HA Community under Local apps and Install. Allow time for the first Docker build.
3. Use the Discord developer portal Bot page for this application. If a token was never saved, Reset Token invalidates the previous token. Enter the token only in the private app configuration field. Do not put it into chats, logs, screenshots or Git. Treat HA backups as sensitive.
4. Keep live posting off. Set the three text channel names or IDs and start. In preview, the log lists visible text channels and the server ID for the uniquely named Alarmdotcom Home Assistant server. For a renamed server enter its ID manually. If a destination is missing, fix the name or permissions and restart. The bot needs View Channels and Send Messages in the chosen channels. Keep Administrator off. Restrict other channels using Discord permission overrides.
5. Confirm the three destinations in the log, then use their numeric IDs to prevent name changes from rerouting posts. Enter the server ID. When ready, enable live posting, save, restart and verify all four GitHub checks. Enable Start on boot. In Discord try /support and /releases. Their responses are private. The dedicated app replaces its server-specific command list on live startup.
6. To stop notifications, stop the app. Preview mode uses separate history. Existing commands may remain listed in Discord when the bot is offline.

## Behavior and recovery

Checks public releases and issue/PR activity in pyalarmdotcom/alarmdotcom and ibasebcast/ha-alarmdotcom every 10 minutes by default. First successful check per feed and mode silently records existing entries. A release tag shared by both repositories announces once. Issue and PR messages include only links, numbers, state and comment counts. No issue text or mentions are forwarded. Preview logs new activity without posting. Discord reconnects automatically during normal connection interruptions. After configuration errors, correct settings and restart.

History is stored in /data. Polling captures the latest 100 entries per feed and can combine changes or miss very busy periods. A crash just after delivery can repeat a message. After a long outage check pending updates before restarting live mode. This is a community notification tool, independent of alarm monitoring.

## Private repository builds

Open Actions, select the latest successful Validate Home Assistant app run and download the alarmdotcom-community-local artifact while signed in. Extract it into the local addons share. Never embed a GitHub access token in the repository URL. The Discord bot token belongs only in the installed app configuration. For updates, replace the app folder, refresh the store and rebuild the local app while retaining its data.
