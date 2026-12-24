import asyncio
import re

import discord

from ..util import log, millis_from
from .common import invoke_bump

DISBOARD_APPLICATION_ID = 302050872383242240


async def bump(
    client: discord.Client,
    channel: discord.TextChannel,
) -> int:
    try:
        message = await invoke_bump(client, channel, DISBOARD_APPLICATION_ID)
    except (discord.HTTPException, asyncio.TimeoutError, RuntimeError) as error:
        log(f"DISBOARD interaction failed ({error}); retrying in 1 minute")
        return millis_from(minutes=1)

    description = message.embeds[0].description if message.embeds else None
    if message.content.startswith("The DISBOARD API") or (
        description and description.startswith("The DISBOARD API")
    ):
        log("DISBOARD API is down; retrying in 1 minute")
        return millis_from(minutes=1)

    if description and description.startswith("Please wait"):
        match = re.search(r"(\d+) minutes?", description)
        if not match:
            raise RuntimeError("DISBOARD cooldown message format changed")
        minutes = int(match.group(1))
        log(f"Need to wait {minutes} minutes until bumping again")
        return millis_from(minutes=minutes + 1)

    log("Bumped DISBOARD")
    return millis_from(hours=2, minutes=1)
