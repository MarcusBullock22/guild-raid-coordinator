import discord

from .client import bot
from .settings import GUILD, GUILD_ID
from .storage import connect, init_db
from .views import ClassView, SignupView


@bot.event
async def on_ready():
    print(f"Connected as {bot.user} (guild {GUILD_ID})")


# Automatically welcome new members with the Visitor rank.
# Requires the Server Members Intent and Manage Roles permission.
@bot.event
async def on_member_join(member: discord.Member):
    visitor = discord.utils.get(member.guild.roles, name="Visitor")
    if visitor is None:
        print(f"Visitor role not found in {member.guild.name}; run /swamp_setup.")
        return
    try:
        await member.add_roles(visitor, reason="Automatic Visitor role on join")
    except (discord.Forbidden, discord.HTTPException) as exc:
        print(f"Could not assign Visitor to {member} ({member.id}): {exc}")


# Remove Visitor whenever an officer promotes a member to a guild rank.
@bot.event
async def on_member_update(before: discord.Member, after: discord.Member):
    promoted_names = {"Swamp Dweller", "Raider", "Raid Leader", "Swamp Council"}
    visitor = discord.utils.get(after.guild.roles, name="Visitor")
    if visitor is None or visitor not in after.roles:
        return
    # Only act when a qualifying rank was newly added (not on unrelated updates).
    before_ids = {role.id for role in before.roles}
    newly_promoted = any(
        role.name in promoted_names and role.id not in before_ids
        for role in after.roles
    )
    if not newly_promoted:
        return
    try:
        await after.remove_roles(visitor, reason="Promoted from Visitor")
    except (discord.Forbidden, discord.HTTPException) as exc:
        print(f"Could not remove Visitor from {after} ({after.id}): {exc}")


@bot.event
async def setup_hook():
    init_db()
    bot.add_view(ClassView())
    with connect() as c:
        raids = c.execute(
            "SELECT id FROM raids WHERE message_id IS NOT NULL"
        ).fetchall()
    for raid in raids:
        bot.add_view(SignupView(raid["id"]))
    await bot.tree.sync(guild=GUILD)
