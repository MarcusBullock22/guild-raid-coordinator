import discord
from discord import app_commands

from .client import bot
from .settings import CATEGORIES, CLASSES, GUILD, ROLE_NAMES, ROLES, RULE_SECTIONS
from .views import ClassView


@bot.tree.command(
    name="swamp_setup",
    description="Create guild channels, roles and role selection menu",
    guild=GUILD,
)
@app_commands.default_permissions(administrator=True)
@app_commands.checks.has_permissions(administrator=True)
async def swamp_setup(interaction: discord.Interaction):
    await interaction.response.defer(ephemeral=True, thinking=True)
    guild = interaction.guild
    me = guild.me
    if (
        not me.guild_permissions.manage_channels
        or not me.guild_permissions.manage_roles
    ):
        return await interaction.followup.send(
            "Bot requires Manage Channels and Manage Roles.", ephemeral=True
        )
    for name in (
        ROLE_NAMES
        + list(CLASSES)
        + ROLES
        + [f"Spec: {c} - {s}" for c, ss in CLASSES.items() for s in ss]
    ):
        if not discord.utils.get(guild.roles, name=name):
            await guild.create_role(name=name, reason="The Swamp initial setup")
    officers = [
        discord.utils.get(guild.roles, name=n) for n in ("Swamp Council", "Raid Leader")
    ]
    for cat_name, items in CATEGORIES.items():
        category = discord.utils.get(guild.categories, name=cat_name)
        if category is None:
            overrides = {}
            if cat_name == "👑 THE INNER SWAMP":
                overrides = {
                    guild.default_role: discord.PermissionOverwrite(view_channel=False),
                    me: discord.PermissionOverwrite(
                        view_channel=True, send_messages=True, connect=True
                    ),
                }
                for officer in officers:
                    if officer:
                        overrides[officer] = discord.PermissionOverwrite(
                            view_channel=True, send_messages=True, connect=True
                        )
            category = await guild.create_category(
                cat_name, overwrites=overrides, reason="The Swamp initial setup"
            )
        for kind, name in items:
            exists = discord.utils.get(category.channels, name=name)
            if exists is None:
                if kind == "text":
                    await guild.create_text_channel(
                        name, category=category, reason="The Swamp initial setup"
                    )
                else:
                    await guild.create_voice_channel(
                        name, category=category, reason="The Swamp initial setup"
                    )
    # Restrict the entire raiding category to the Raider rank and guild leadership.
    # Explicitly sync existing child channels so rerunning setup updates old servers.
    raid_category = discord.utils.get(guild.categories, name="⚔️ RAIDING GROUNDS")
    if raid_category is not None:
        allowed_names = ("Raider", "Raid Leader", "Swamp Council")
        raid_overwrites = {
            guild.default_role: discord.PermissionOverwrite(view_channel=False),
            me: discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True,
                read_message_history=True,
                embed_links=True,
                connect=True,
                speak=True,
            ),
        }
        for rank_name in allowed_names:
            rank = discord.utils.get(guild.roles, name=rank_name)
            if rank is not None:
                raid_overwrites[rank] = discord.PermissionOverwrite(
                    view_channel=True,
                    send_messages=True,
                    read_message_history=True,
                    connect=True,
                    speak=True,
                )
        await raid_category.edit(
            overwrites=raid_overwrites, reason="Raider-only channel access"
        )
        for raid_channel in raid_category.channels:
            await raid_channel.edit(
                sync_permissions=True, reason="Sync Raider-only access"
            )
    channel = discord.utils.get(guild.text_channels, name="choose-your-roles")
    # Avoid duplicate panels on repeated setup runs.
    found = False
    async for msg in channel.history(limit=100):
        if (
            msg.author.id == bot.user.id
            and msg.embeds
            and msg.embeds[0].title == "🌿 Welcome to The Swamp"
        ):
            found = True
            break
    if not found:
        e = discord.Embed(
            title="🌿 Welcome to The Swamp",
            description="Horde · WoW Forever\nSelect your **main class**, **specialization**, and **raid role** below. You can change them anytime.",
            color=discord.Color.dark_green(),
        )
        await channel.send(embed=e, view=ClassView())
    await interaction.followup.send(
        "Server categories, channels, roles and self-assignment panel are ready. Run this command again safely to add missing items.",
        ephemeral=True,
    )


@bot.tree.command(
    name="post_rules",
    description="Publish or update the official guild rules embed",
    guild=GUILD,
)
@app_commands.default_permissions(administrator=True)
@app_commands.checks.has_permissions(administrator=True)
async def post_rules(interaction: discord.Interaction):
    await interaction.response.defer(ephemeral=True, thinking=True)
    guild = interaction.guild
    channel = discord.utils.get(guild.text_channels, name="guild-rules")
    if channel is None:
        return await interaction.followup.send(
            "Could not find #guild-rules. Run /swamp_setup first.", ephemeral=True
        )

    embeds = []
    for i in range(0, len(RULE_SECTIONS), 5):
        first = i == 0
        embed = discord.Embed(
            title="🐊 THE SWAMP — GUILD RULES",
            description=(
                "**WoW Forever | Horde | For the Horde!**\nWelcome to The Swamp! Have fun, conquer content, collect loot, and look after your guildmates."
                if first
                else None
            ),
            color=discord.Color.dark_green(),
        )
        for name, value in RULE_SECTIONS:
            embed.add_field(name=name, value=value, inline=False)
            embed.set_footer(
                text="Have fun. Kill bosses. Get loot. Don’t be a dick. • Lok’tar Ogar!"
            )
        embeds = [embed]

    try:
        existing = None
        async for msg in channel.history(limit=100):
            if (
                msg.author.id == bot.user.id
                and msg.embeds
                and msg.embeds[0].title == "🐊 THE SWAMP — GUILD RULES"
            ):
                existing = msg
                break
        if existing:
            await existing.edit(embeds=embeds)
            action = "updated"
        else:
            existing = await channel.send(embeds=embeds)
            action = "posted"
    except discord.Forbidden:
        return await interaction.followup.send(
            "I need View Channel, Send Messages, Embed Links, and Read Message History permissions in #guild-rules.",
            ephemeral=True,
        )
    except discord.HTTPException as exc:
        return await interaction.followup.send(
            f"Could not publish rules: {exc}", ephemeral=True
        )
    await interaction.followup.send(
        f"Guild rules {action} in {channel.mention}: {existing.jump_url}",
        ephemeral=True,
    )


@post_rules.error
async def post_rules_error(interaction: discord.Interaction, error):
    if isinstance(error, app_commands.MissingPermissions):
        if not interaction.response.is_done():
            await interaction.response.send_message(
                "Administrator permission required.", ephemeral=True
            )
    else:
        print("Post rules error:", repr(error))
        if not interaction.response.is_done():
            await interaction.response.send_message(
                "Could not post rules. Check the bot logs.", ephemeral=True
            )


@swamp_setup.error
async def setup_error(interaction, error):
    if isinstance(error, app_commands.MissingPermissions):
        await interaction.response.send_message(
            "Administrator permission required.", ephemeral=True
        )
    else:
        print("Setup error:", repr(error))
        if not interaction.response.is_done():
            await interaction.response.send_message(
                "Setup failed. Check the bot logs.", ephemeral=True
            )
