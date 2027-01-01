# autobump

A Discord selfbot that automatically bumps DISBOARD, DiscordHome, and Discodus listings.
It uses [`discord.py-self`](https://github.com/dolfies/discord.py-self) for Discord interactions.

Credit to [Lozarth/Disboard-Auto-Bump-Selfbot](https://github.com/Lozarth/Disboard-Auto-Bump-Selfbot)
for the original DISBOARD bumping code and inspiration.

> **Warning:** Discord does not officially support or permit selfbots. Using a user account
> token with automation may result in account restrictions or termination. Use this software
> only if you understand and accept that risk.

## Requirements

- Python 3.10 or newer
- A Discord user account token (not a bot token)

Install the dependencies:

```sh
python -m pip install -r requirements.txt
```

Create a `.env` file:

```sh
DISCORD_TOKEN=

# Optional user to DM if an error occurs
CONTACT_USER_ID=

# Configure one or more bump channels
DISBOARD_CHANNEL_ID=
DISCORDHOME_CHANNEL_ID=
DISCODUS_CHANNEL_ID=
```

Start the process in the foreground with:

```sh
python main.py
```

Press `Ctrl+C` to stop it cleanly.

## Aliucord plugin

The `aliucord-plugin` directory contains an Aliucord plugin for DISBOARD only. Build it from
that directory with:

```sh
./gradlew :plugins:Autobump:make
```

In Aliucord, run `/autobump` in the server channel where DISBOARD is installed to enable
automatic bumps; run it again to disable them. The plugin sends the real DISBOARD `/bump`
application command every 2 hours and 1 minute while Aliucord is running, and retries after
one minute if a request fails. It resumes automatically after restarting Aliucord.

> **Warning:** Like the Python client above, this automates a user account and may violate
> Discord's terms or lead to account restrictions. Use at your own risk.
