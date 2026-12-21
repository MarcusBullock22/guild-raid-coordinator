import os

import discord
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN", "")
GUILD_ID = int(os.getenv("GUILD_ID", "0"))
DB = os.getenv("DATABASE_PATH", "swamp.sqlite3")
if not TOKEN or not GUILD_ID:
    raise RuntimeError("Set DISCORD_TOKEN and GUILD_ID in .env")
GUILD = discord.Object(id=GUILD_ID)
CLASSES = {
    "Warrior": ["Arms", "Fury", "Protection"],
    "Shaman": ["Elemental", "Enhancement", "Restoration"],
    "Druid": ["Balance", "Feral Combat", "Restoration"],
    "Priest": ["Discipline", "Holy", "Shadow"],
    "Mage": ["Arcane", "Fire", "Frost"],
    "Warlock": ["Affliction", "Demonology", "Destruction"],
    "Rogue": ["Assassination", "Combat", "Subtlety"],
    "Hunter": ["Beast Mastery", "Marksmanship", "Survival"],
}
ROLES = ["Tank", "Healer", "DPS", "Flex"]
ROLE_NAMES = [
    "Swamp Council",
    "Raid Leader",
    "Raider",
    "Swamp Dweller",
    "Tadpole",
    "Visitor",
]
CATEGORIES = {
    "🌿 THE SWAMP ENTRANCE": [
        ("text", "guild-rules"),
        ("text", "announcements"),
        ("text", "introductions"),
        ("text", "choose-your-roles"),
    ],
    "💬 THE MUD PIT": [
        ("text", "general"),
        ("text", "screenshots-and-clips"),
        ("text", "memes"),
        ("text", "addons-and-weakauras"),
        ("voice", "Swamp Lounge"),
        ("voice", "AFK"),
    ],
    "⚔️ RAIDING GROUNDS": [
        ("text", "raid-schedule"),
        ("text", "raid-signups"),
        ("text", "raid-rosters"),
        ("text", "logs-and-performance"),
        ("text", "strategies-and-guides"),
        ("text", "loot-discussion"),
        ("voice", "Raid Group 1"),
        ("voice", "Raid Group 2"),
    ],
    "🐸 SWAMP ADVENTURES": [
        ("text", "dungeons"),
        ("text", "pvp"),
        ("text", "professions-and-trading"),
        ("text", "world-buffs"),
        ("voice", "Dungeon Party 1"),
        ("voice", "Dungeon Party 2"),
    ],
    "👑 THE INNER SWAMP": [
        ("text", "officer-chat"),
        ("text", "guild-management"),
        ("voice", "Officer Meeting"),
    ],
}

RULE_SECTIONS = [
    (
        "🌿 1. Respect Your Fellow Swamp Dwellers",
        "Treat members with respect. Friendly banter is welcome; harassment, discrimination, bullying, and personal attacks are not. Resolve disagreements civilly.",
    ),
    (
        "⚔️ 2. Leave the Drama Outside",
        "Do not stir up arguments, spread rumors, or create divisions. Handle disputes privately or ask an officer for help.",
    ),
    (
        "🛡️ 3. Raiding Is a Team Effort",
        "If you sign up, arrive on time and prepared with repaired gear, appropriate consumables, and encounter knowledge. Update your signup if plans change. Listen to raid leaders and give constructive feedback. **Real life comes first—communicate when possible.**",
    ),
    (
        "💰 4. Loot Fairly, Play Fairly",
        "Follow the announced loot rules. No ninja looting, scamming, or misleading guildmates. Bring loot disputes to officers privately.",
    ),
    (
        "🐸 5. Help the Guild Grow",
        "Help with quests, dungeons, professions, and questions when you can. Nobody owes anyone a carry. Be patient with newer players and do not take advantage of generosity.",
    ),
    (
        "💬 6. Keep Discord Enjoyable",
        "Use channels appropriately. Avoid spam, disruptive soundboards, and unnecessary mass mentions. No explicit public content, malicious links, scams, or sharing private information without permission.",
    ),
    (
        "🎭 7. Keep Your Guild Roles Updated",
        "Select your class, specialization, and raid role in <#1568305688571150438>. Choose Flex if you regularly fill different roles, and keep your information current.",
    ),
    (
        "👑 8. Respect Guild Leadership",
        "Respect officers and raid leaders during organized activities. Feedback is welcome, and leadership is held to the same rules as everyone else.",
    ),
    (
        "🚫 9. No Cheating or Exploiting",
        "Follow WoW Forever's rules and Discord's Terms of Service. No prohibited cheating, exploiting, automation, or real-money trading that risks the guild or its members.",
    ),
    (
        "⚖️ 10. Common Sense Applies",
        "Do not deliberately make the guild worse for others. Depending on severity, violations may lead to warnings, restrictions, or removal.",
    ),
]

RAID_NAMES = [
    "Molten Core",
    "Onyxia",
    "Blackwing Lair",
    "Zul’Gurub",
    "Ruins of Ahn’Qiraj (AQ20)",
    "Temple of Ahn’Qiraj (AQ40)",
    "Naxxramas",
    "Custom",
]
