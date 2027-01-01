package com.trustytrojan.autobump

import android.content.Context
import com.aliucord.Http
import com.aliucord.Utils
import com.aliucord.annotations.AliucordPlugin
import com.aliucord.api.CommandsAPI.CommandResult
import com.aliucord.entities.Plugin
import com.aliucord.utils.GsonUtils
import com.discord.models.domain.NonceGenerator
import com.discord.stores.StoreStream
import com.discord.utilities.time.ClockFactory
import java.util.UUID
import java.util.concurrent.Future
import java.util.concurrent.TimeUnit

@AliucordPlugin
class Autobump : Plugin() {
    private var bumpTask: Future<*>? = null

    override fun start(context: Context) {
        commands.registerCommand("autobump", "Toggle automatic DISBOARD bumps in this server") { ctx ->
            val channel = ctx.currentChannel
            val guildId = channel.guildId
            if (guildId == null || guildId == 0L) {
                return@registerCommand CommandResult("Use this command in a server text channel.", null, false)
            }

            if (settings.getBool("enabled", false)) {
                settings.setBool("enabled", false)
                settings.setLong("channelId", 0L)
                settings.setLong("guildId", 0L)
                stopBumping()
                CommandResult("DISBOARD autobumping disabled.", null, false)
            } else {
                settings.setLong("channelId", channel.id)
                settings.setLong("guildId", guildId)
                settings.setBool("enabled", true)
                startBumping(channel.id, guildId)
                CommandResult(
                    "DISBOARD autobumping enabled in <#${channel.id}>. Use /autobump again to disable it.",
                    null,
                    false,
                )
            }
        }

        if (settings.getBool("enabled", false)) {
            val channelId = settings.getLong("channelId", 0L)
            val guildId = settings.getLong("guildId", 0L)
            if (channelId != 0L && guildId != 0L) startBumping(channelId, guildId)
        }
    }

    override fun stop(context: Context) {
        stopBumping()
        commands.unregisterAll()
    }

    @Synchronized
    private fun startBumping(channelId: Long, guildId: Long) {
        if (bumpTask?.isDone == false) return

        bumpTask = Utils.threadPool.submit {
            while (!Thread.currentThread().isInterrupted && settings.getBool("enabled", false)) {
                val delay = try {
                    bump(channelId, guildId)
                    SUCCESS_INTERVAL_MINUTES
                } catch (error: Exception) {
                    logger.error("DISBOARD bump failed; retrying in one minute", error)
                    RETRY_INTERVAL_MINUTES
                }

                try {
                    TimeUnit.MINUTES.sleep(delay)
                } catch (_: InterruptedException) {
                    Thread.currentThread().interrupt()
                }
            }
        }
    }

    @Synchronized
    private fun stopBumping() {
        bumpTask?.cancel(true)
        bumpTask = null
    }

    private fun bump(channelId: Long, guildId: Long) {
        val indexResponse = Http.Request
            .newDiscordRNRequest("/guilds/$guildId/application-command-index")
            .execute()
        val index = indexResponse.use {
            it.assertOk()
            it.json(GsonUtils.gsonRestApi, Map::class.java)
        }
        val applicationCommands = index["application_commands"] as? List<*>
            ?: throw IllegalStateException("Discord returned no application command index")
        val bumpCommand = applicationCommands
            .asSequence()
            .mapNotNull { it as? Map<*, *> }
            .firstOrNull {
                it["application_id"]?.toString() == DISBOARD_APPLICATION_ID &&
                    it["name"] == "bump" &&
                    (it["type"] as? Number)?.toInt() == 1
            } ?: throw IllegalStateException("DISBOARD /bump command is unavailable in this channel")

        val commandId = bumpCommand["id"]?.toString()
            ?: throw IllegalStateException("DISBOARD /bump command has no ID")
        val commandVersion = bumpCommand["version"]?.toString()
            ?: throw IllegalStateException("DISBOARD /bump command has no version")
        val data = mapOf(
            "application_command" to bumpCommand,
            "attachments" to emptyList<Any>(),
            "id" to commandId,
            "name" to "bump",
            "options" to emptyList<Any>(),
            "type" to 1,
            "version" to commandVersion,
        )
        val payload = mapOf(
            "application_id" to DISBOARD_APPLICATION_ID,
            "channel_id" to channelId.toString(),
            "data" to data,
            "guild_id" to guildId.toString(),
            "nonce" to NonceGenerator.computeNonce(ClockFactory.get()).toString(),
            "session_id" to UUID.randomUUID().toString(),
            "type" to 2,
        )
        val response = Http.Request.newDiscordRNRequest("/interactions", "POST")
            .executeWithJson(GsonUtils.gsonRestApi, payload)
        response.use {
            it.assertOk()
        }
        logger.info("Sent DISBOARD /bump in channel $channelId")
    }

    companion object {
        private const val DISBOARD_APPLICATION_ID = "302050872383242240"
        private const val SUCCESS_INTERVAL_MINUTES = 121L
        private const val RETRY_INTERVAL_MINUTES = 1L
    }
}
