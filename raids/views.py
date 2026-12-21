from datetime import datetime, timezone

import discord

from .settings import CLASSES, ROLES
from .storage import connect, get_profile, get_raid, get_signups


def raid_embed(raid_id):
    raid = get_raid(raid_id)
    if raid is None:
        return discord.Embed(title="Raid not found")
    rows = get_signups(raid_id)
    going = [r for r in rows if r["status"] == "Going"]
    tentative = [r for r in rows if r["status"] == "Tentative"]
    declined = [r for r in rows if r["status"] == "Declined"]
    confirmed, waiting = going[: raid["capacity"]], going[raid["capacity"] :]
    when = datetime.fromisoformat(raid["starts_at"])
    stamp = int(when.timestamp())
    e = discord.Embed(
        title=f"⚔️ {raid['name']} · Raid #{raid_id}",
        description=f"Starts <t:{stamp}:F> (<t:{stamp}:R>)\nCapacity: **{len(confirmed)}/{raid['capacity']}** · Waitlist: **{len(waiting)}**",
        color=discord.Color.dark_green(),
    )

    def format_people(items):
        lines = [
            f"<@{r['user_id']}> — {r['class_name'] or '?'} / {r['spec'] or '?'} / {r['raid_role'] or '?'}"
            for r in items
        ]
        result = "\n".join(lines) or "None"
        return result[:1000] + ("…" if len(result) > 1000 else "")

    e.add_field(
        name=f"✅ Confirmed ({len(confirmed)})",
        value=format_people(confirmed),
        inline=False,
    )
    e.add_field(
        name=f"⏳ Waitlist ({len(waiting)})", value=format_people(waiting), inline=False
    )
    e.add_field(
        name=f"❔ Tentative ({len(tentative)})",
        value=format_people(tentative),
        inline=False,
    )
    e.add_field(
        name=f"❌ Declined ({len(declined)})", value=str(len(declined)), inline=True
    )
    e.set_footer(
        text="Register your class/spec/role first in #choose-your-roles. Waitlist is first-come, first-served."
    )
    return e


class ClassSelect(discord.ui.Select):
    def __init__(self):
        super().__init__(
            placeholder="1. Select your main class",
            options=[discord.SelectOption(label=x) for x in CLASSES],
            custom_id="swamp:class",
        )

    async def callback(self, interaction):
        cls = self.values[0]
        await interaction.response.send_message(
            f"Choose a specialization for **{cls}**:",
            view=SpecView(cls),
            ephemeral=True,
        )


class ClassView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(ClassSelect())


class SpecSelect(discord.ui.Select):
    def __init__(self, cls):
        self.cls = cls
        super().__init__(
            placeholder="2. Select your specialization",
            options=[discord.SelectOption(label=x) for x in CLASSES[cls]],
        )

    async def callback(self, interaction):
        await interaction.response.send_message(
            f"Choose your raid role for **{self.cls} / {self.values[0]}**:",
            view=RaidRoleView(self.cls, self.values[0]),
            ephemeral=True,
        )


class SpecView(discord.ui.View):
    def __init__(self, cls):
        super().__init__(timeout=300)
        self.add_item(SpecSelect(cls))


class RaidRoleSelect(discord.ui.Select):
    def __init__(self, cls, spec):
        self.cls, self.spec = cls, spec
        super().__init__(
            placeholder="3. Choose your raid role",
            options=[discord.SelectOption(label=r) for r in ROLES],
        )

    async def callback(self, interaction):
        if not isinstance(interaction.user, discord.Member):
            return await interaction.response.send_message(
                "Use this inside the guild.", ephemeral=True
            )
        role = self.values[0]
        with connect() as c:
            c.execute(
                "INSERT INTO profiles(user_id,class_name,spec,raid_role) VALUES(?,?,?,?) ON CONFLICT(user_id) DO UPDATE SET class_name=excluded.class_name,spec=excluded.spec,raid_role=excluded.raid_role",
                (interaction.user.id, self.cls, self.spec, role),
            )
        # This updates primary character roles; never touches officer/admin roles.
        guild = interaction.guild
        managed_names = (
            set(CLASSES)
            | set(ROLES)
            | {f"Spec: {c} - {s}" for c, ss in CLASSES.items() for s in ss}
        )
        remove = [
            r
            for r in interaction.user.roles
            if r.name in managed_names
            and r.name not in (self.cls, role, f"Spec: {self.cls} - {self.spec}")
        ]
        add = [
            r
            for r in (
                discord.utils.get(guild.roles, name=self.cls),
                discord.utils.get(guild.roles, name=role),
                discord.utils.get(guild.roles, name=f"Spec: {self.cls} - {self.spec}"),
            )
            if r and r not in interaction.user.roles
        ]
        try:
            if remove:
                await interaction.user.remove_roles(
                    *remove, reason="Swamp Keeper profile update"
                )
            if add:
                await interaction.user.add_roles(
                    *add, reason="Swamp Keeper profile update"
                )
            await interaction.response.send_message(
                f"Profile saved: **{self.cls} / {self.spec} / {role}**. Your Discord roles have been updated.",
                ephemeral=True,
            )
        except discord.Forbidden:
            await interaction.response.send_message(
                f"Profile saved: **{self.cls} / {self.spec} / {role}**. An officer must move the bot role above class/raid roles to enable automatic Discord role updates.",
                ephemeral=True,
            )


class RaidRoleView(discord.ui.View):
    def __init__(self, cls, spec):
        super().__init__(timeout=300)
        self.add_item(RaidRoleSelect(cls, spec))


class SignupView(discord.ui.View):
    def __init__(self, raid_id):
        super().__init__(timeout=None)
        self.raid_id = raid_id
        for label, style, status in [
            ("Going", discord.ButtonStyle.success, "Going"),
            ("Tentative", discord.ButtonStyle.primary, "Tentative"),
            ("Decline", discord.ButtonStyle.secondary, "Declined"),
        ]:
            button = discord.ui.Button(
                label=label, style=style, custom_id=f"swamp:raid:{raid_id}:{status}"
            )

            async def handler(interaction, chosen=status):
                await self.signup(interaction, chosen)

            button.callback = handler
            self.add_item(button)

    async def signup(self, interaction, status):
        if get_raid(self.raid_id) is None:
            return await interaction.response.send_message(
                "This raid no longer exists.", ephemeral=True
            )
        if status != "Declined" and get_profile(interaction.user.id) is None:
            return await interaction.response.send_message(
                "Register your class, spec, and raid role in #choose-your-roles first.",
                ephemeral=True,
            )
        with connect() as c:
            c.execute(
                "INSERT INTO signups(raid_id,user_id,status,updated_at) VALUES(?,?,?,?) ON CONFLICT(raid_id,user_id) DO UPDATE SET status=excluded.status,updated_at=excluded.updated_at",
                (
                    self.raid_id,
                    interaction.user.id,
                    status,
                    datetime.now(timezone.utc).isoformat(),
                ),
            )
        await interaction.response.send_message(
            f"Your signup is now **{status}**. If the raid is full, Going signups join the waitlist.",
            ephemeral=True,
        )
        try:
            await interaction.message.edit(embed=raid_embed(self.raid_id), view=self)
        except (discord.Forbidden, discord.HTTPException):
            pass
