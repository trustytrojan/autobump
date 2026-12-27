import asyncio
import re
import time

import discord

from ..util import log, millis_from
from .common import invoke_bump

DISCODUS_APPLICATION_ID = 1159147139960676422


async def bump(
    client: discord.Client,
    channel: discord.TextChannel,
) -> int:
    try:
        message = await invoke_bump(client, channel, DISCODUS_APPLICATION_ID)
    except (discord.HTTPException, asyncio.TimeoutError, RuntimeError) as error:
        log(f"DISCODUS interaction failed ({error}); retrying in 1 minute")
        return millis_from(minutes=1)

    description = message.embeds[0].description if message.embeds else None
    if description and "already bumped" in description:
        match = re.search(r"<t:(\d+):R>", description)
        if not match:
            raise RuntimeError("Could not parse DISCODUS cooldown timestamp")
        next_bump = int(match.group(1))
        delay = next_bump - int(time.time()) + 60
        if delay <= 0:
            raise RuntimeError("DISCODUS returned a cooldown timestamp in the past")
        hours, remainder = divmod(delay, 3_600)
        log(f"Need to wait {hours}h {remainder // 60}m to bump again")
        return delay * 1_000

    log("Bumped DISCODUS")
    return millis_from(hours=2, minutes=1)
