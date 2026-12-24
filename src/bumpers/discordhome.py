import asyncio
import re

import discord

from ..util import (
    calculate_expression,
    challenge_expression,
    log,
    millis_from,
)
from .common import invoke_bump, wait_for_message_edit

DISCORDHOME_APPLICATION_ID = 826100334534328340


async def bump(
    client: discord.Client,
    channel: discord.TextChannel,
) -> int:
    try:
        message = await invoke_bump(client, channel, DISCORDHOME_APPLICATION_ID)
    except (discord.HTTPException, asyncio.TimeoutError, RuntimeError) as error:
        log(f"DiscordHome interaction failed ({error}); retrying in 1 minute")
        return millis_from(minutes=1)

    embed = message.embeds[0] if message.embeds else None
    if embed:
        description = embed.description or ""
        if "Unfortunately" in description:
            match = re.search(r"(\d+)\s*hours?\s*(\d+)\s*minutes?", description)
            if not match:
                raise RuntimeError("DiscordHome cooldown message format changed")
            hours, minutes = int(match.group(1)), int(match.group(2)) + 1
            log(f"Need to wait {hours}h {minutes}m until bumping again")
            return millis_from(hours=hours, minutes=minutes)

        if embed.title == "Bump Error!":
            raise RuntimeError(description or "DiscordHome returned a bump error")

        if "listing fresh" in description:
            log("Bumped DiscordHome")
            return millis_from(hours=2, minutes=1)

    if "Please answer the question below" in message.content:
        expression = challenge_expression(message.content)
        result = calculate_expression(expression)
        answer = (
            str(int(result))
            if isinstance(result, float) and result.is_integer()
            else str(result)
        )
        button = next(
            (
                component
                for row in message.components
                if isinstance(row, discord.ActionRow)
                for component in row.children
                if isinstance(component, discord.Button)
                and component.custom_id is not None
                and not component.disabled
                and component.label == answer
            ),
            None,
        )
        if button is None:
            raise RuntimeError("Could not find the matching DiscordHome answer button")

        for attempt in range(5):
            edit_waiter = asyncio.create_task(
                wait_for_message_edit(client, message)
            )
            try:
                await button.click()
                message = await edit_waiter
                break
            except (discord.HTTPException, asyncio.TimeoutError) as error:
                edit_waiter.cancel()
                await asyncio.gather(edit_waiter, return_exceptions=True)
                if attempt == 4:
                    log(
                        "Could not submit the DiscordHome answer after 5 attempts; "
                        "retrying in 2 minutes"
                    )
                    return millis_from(minutes=2)
                log(f"DiscordHome answer attempt failed ({error}); retrying")
                await asyncio.sleep(1)
            except BaseException:
                edit_waiter.cancel()
                await asyncio.gather(edit_waiter, return_exceptions=True)
                raise

        if message.embeds and message.embeds[0].description:
            if "listing fresh" in message.embeds[0].description:
                log("Bumped DiscordHome after answering the math question")
                return millis_from(hours=2, minutes=1)
        raise RuntimeError("DiscordHome did not confirm the bump after the challenge")

    raise RuntimeError("DiscordHome returned an unrecognized bump response")
