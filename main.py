import asyncio
import logging
import os
import signal
from collections.abc import Awaitable, Callable

import discord
from dotenv import load_dotenv

from src.bumpers import discordhome, discodus, disboard
from src.util import log, millis_from


BUMPER_CONFIG = (
    ("DISBOARD_CHANNEL_ID", disboard.bump),
    ("DISCORDHOME_CHANNEL_ID", discordhome.bump),
    ("DISCODUS_CHANNEL_ID", discodus.bump),
)


def load_config() -> tuple[str, dict[str, int], int | None]:
    load_dotenv()
    token = os.getenv("DISCORD_TOKEN")
    if not token:
        raise RuntimeError("DISCORD_TOKEN is required")

    channel_ids: dict[str, int] = {}
    for environment_name, _ in BUMPER_CONFIG:
        value = os.getenv(environment_name)
        if value:
            try:
                channel_ids[environment_name] = int(value)
            except ValueError as error:
                raise RuntimeError(f"{environment_name} must be a numeric channel ID") from error
    if not channel_ids:
        raise RuntimeError("At least one bump channel ID must be configured")

    contact_id = os.getenv("CONTACT_USER_ID")
    try:
        contact_user_id = int(contact_id) if contact_id else None
    except ValueError as error:
        raise RuntimeError("CONTACT_USER_ID must be a numeric user ID") from error
    return token, channel_ids, contact_user_id


async def run() -> None:
    token, channel_ids, contact_user_id = load_config()
    client = discord.Client()
    contact_user: discord.User | None = None
    started = False
    background_tasks: set[asyncio.Task[None]] = set()

    async def notify(message: str) -> None:
        if contact_user is None:
            return
        try:
            await contact_user.send(message[:1_900])
        except discord.HTTPException as error:
            log(f"Failed to send a notification to contact user: {error}")

    async def bump_loop(
        channel: discord.TextChannel,
        bumper: Callable[[discord.Client, discord.TextChannel], Awaitable[int]],
    ) -> None:
        while not client.is_closed():
            try:
                delay_ms = await bumper(client, channel)
            except asyncio.CancelledError:
                raise
            except Exception as error:
                logging.exception("Bump loop failed for channel %s", channel.id)
                await notify(f"Autobump error in channel {channel.id}:\n```py\n{error}\n```")
                delay_ms = millis_from(minutes=1)

            log(
                f"Next bump in channel {channel.id}: "
                f"{(delay_ms // 1_000)} seconds"
            )
            await asyncio.sleep(delay_ms / 1_000)

    @client.event
    async def on_ready() -> None:
        nonlocal contact_user, started
        if started:
            return
        started = True
        log(f"Logged in as {client.user}")
        try:
            if contact_user_id is not None:
                contact_user = await client.fetch_user(contact_user_id)
                log(f"Fetched contact user {contact_user.id} ({contact_user.name})")

            for environment_name, bumper in BUMPER_CONFIG:
                channel_id = channel_ids.get(environment_name)
                if channel_id is None:
                    continue
                channel = await client.fetch_channel(channel_id)
                if not isinstance(channel, discord.TextChannel):
                    raise RuntimeError(
                        f"Channel {channel_id} is not an accessible text channel"
                    )
                task = asyncio.create_task(bump_loop(channel, bumper))
                background_tasks.add(task)
                task.add_done_callback(background_tasks.discard)
        except Exception as error:
            logging.exception("Failed to initialize autobump")
            await notify(f"Autobump failed to start:\n```py\n{error}\n```")
            await client.close()

    async def shutdown(received_signal: signal.Signals) -> None:
        log(f"{received_signal.name} received")
        await notify(f"`{received_signal.name}` received; autobump is exiting.")
        await client.close()

    loop = asyncio.get_running_loop()
    for received_signal in (signal.SIGINT, signal.SIGTERM):
        loop.add_signal_handler(
            received_signal,
            lambda received_signal=received_signal: asyncio.create_task(
                shutdown(received_signal)
            ),
        )

    await client.start(token)


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="[%(asctime)s; %(funcName)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    try:
        asyncio.run(run())
    except KeyboardInterrupt:
        pass
