from datetime import datetime, timezone

import discord
from discord import app_commands

from .client import bot
from .settings import GUILD, RAID_NAMES
from .storage import connect, get_raid
from .views import SignupView, raid_embed


@bot.tree.command(
    name="raid_create",
    description="Create a raid signup event (officers/raid leaders)",
    guild=GUILD,
)
@app_commands.describe(
    name="Raid name",
    starts_at="UTC date/time, e.g. 2026-11-15 01:00",
    capacity="Maximum confirmed players (1-40)",
)
@app_commands.choices(name=[app_commands.Choice(name=n, value=n) for n in RAID_NAMES])
async def raid_create(
    interaction: discord.Interaction,
    name: app_commands.Choice[str],
    starts_at: str,
    capacity: app_commands.Range[int, 1, 40] = 40,
):
    member = interaction.user
    if not isinstance(member, discord.Member) or not (
        member.guild_permissions.administrator
        or any(r.name in ("Swamp Council", "Raid Leader") for r in member.roles)
    ):
        return await interaction.response.send_message(
            "Only raid leaders and officers can create raids.", ephemeral=True
        )
    try:
        dt = datetime.strptime(starts_at, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
    except ValueError:
        return await interaction.response.send_message(
            "Use UTC time format YYYY-MM-DD HH:MM.", ephemeral=True
        )
    if dt <= datetime.now(timezone.utc):
        return await interaction.response.send_message(
            "Raid must be scheduled in the future.", ephemeral=True
        )
    channel = discord.utils.get(interaction.guild.text_channels, name="raid-signups")
    if channel is None:
        return await interaction.response.send_message(
            "Run /swamp_setup first.", ephemeral=True
        )
    await interaction.response.defer(ephemeral=True)
    with connect() as c:
        cur = c.execute(
            "INSERT INTO raids(name,starts_at,capacity,creator_id) VALUES(?,?,?,?)",
            (name.value, dt.isoformat(), capacity, member.id),
        )
        raid_id = cur.lastrowid
    view = SignupView(raid_id)
    try:
        message = await channel.send(embed=raid_embed(raid_id), view=view)
    except discord.HTTPException:
        with connect() as c:
            c.execute("DELETE FROM raids WHERE id=?", (raid_id,))
        return await interaction.followup.send(
            "Could not post signup. Check bot permissions.", ephemeral=True
        )
    with connect() as c:
        c.execute(
            "UPDATE raids SET channel_id=?,message_id=? WHERE id=?",
            (channel.id, message.id, raid_id),
        )
    bot.add_view(view)
    await interaction.followup.send(
        f"Raid #{raid_id} posted in {channel.mention}.", ephemeral=True
    )


@bot.tree.command(
    name="raid_roster", description="View the latest roster for a raid", guild=GUILD
)
async def raid_roster(interaction: discord.Interaction, raid_id: int):
    if get_raid(raid_id) is None:
        return await interaction.response.send_message(
            "Raid not found.", ephemeral=True
        )
    await interaction.response.send_message(embed=raid_embed(raid_id), ephemeral=True)


@bot.tree.command(
    name="raid_cancel",
    description="Cancel a raid and remove its signup message",
    guild=GUILD,
)
async def raid_cancel(interaction: discord.Interaction, raid_id: int):
    member = interaction.user
    if not isinstance(member, discord.Member) or not (
        member.guild_permissions.administrator
        or any(r.name in ("Swamp Council", "Raid Leader") for r in member.roles)
    ):
        return await interaction.response.send_message(
            "Only raid leaders and officers can cancel raids.", ephemeral=True
        )
    raid = get_raid(raid_id)
    if raid is None:
        return await interaction.response.send_message(
            "Raid not found.", ephemeral=True
        )
    await interaction.response.defer(ephemeral=True)
    if raid["channel_id"] and raid["message_id"]:
        try:
            channel = bot.get_channel(raid["channel_id"]) or await bot.fetch_channel(
                raid["channel_id"]
            )
            message = await channel.fetch_message(raid["message_id"])
            await message.delete()
        except (discord.NotFound, discord.Forbidden, discord.HTTPException):
            pass
    with connect() as c:
        c.execute("DELETE FROM raids WHERE id=?", (raid_id,))
    await interaction.followup.send(f"Raid #{raid_id} canceled.", ephemeral=True)
