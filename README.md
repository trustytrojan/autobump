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
