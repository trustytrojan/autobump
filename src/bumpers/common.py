import asyncio

import discord

from ..util import log

RESPONSE_TIMEOUT_SECONDS = 30


async def invoke_bump(
    client: discord.Client,
    channel: discord.TextChannel,
    application_id: int,
) -> discord.Message:
    commands = await channel.application_commands()
    command = next(
        (
            candidate
            for candidate in commands
            if candidate.application_id == application_id
            and candidate.name == "bump"
            and isinstance(candidate, discord.SlashCommand)
        ),
        None,
    )
    if command is None:
        raise RuntimeError(
            f"Could not find the /bump command for application {application_id}"
        )

    response_waiter = asyncio.create_task(
        client.wait_for(
            "message",
            timeout=RESPONSE_TIMEOUT_SECONDS,
            check=lambda message: (
                message.channel.id == channel.id
                and message.author.id == application_id
            ),
        )
    )
    try:
        await command(channel)
        response = await response_waiter
    except BaseException:
        response_waiter.cancel()
        await asyncio.gather(response_waiter, return_exceptions=True)
        raise

    if not response.content and not response.embeds:
        try:
            _, response = await client.wait_for(
                "message_edit",
                timeout=RESPONSE_TIMEOUT_SECONDS,
                check=lambda before, after: after.id == response.id,
            )
        except asyncio.TimeoutError as error:
            raise RuntimeError("Timed out waiting for the bump response") from error

    log(f"Received response from application {application_id}")
    return response


async def wait_for_message_edit(
    client: discord.Client,
    message: discord.Message,
) -> discord.Message:
    _, updated = await client.wait_for(
        "message_edit",
        timeout=RESPONSE_TIMEOUT_SECONDS,
        check=lambda before, after: after.id == message.id,
    )
    return updated
