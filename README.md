# The Swamp · Discord raid coordinator

A Discord bot for World of Warcraft guilds. Members register a class, specialization and role. Raid signups update the roster and promote players from a first-come, first-served waitlist.

## Local run

From the repository root in a Python 3.11+ virtual environment:

```sh
python -m pip install -r requirements.txt
python bot.py
```

The process reads `DISCORD_TOKEN` and `GUILD_ID` from its environment. Optional `DATABASE_PATH` defaults to `swamp.sqlite3`. The bot handles interactions while the Python process is running.

## Discord integration

The application requires the Server Members intent and the `bot` and `applications.commands` scopes. Its role needs Manage Roles, Manage Channels, View Channels, Send Messages, Embed Links and Read Message History. Its role sits above the roles it assigns and below officers.

| Command | Behavior |
| --- | --- |
| `/swamp_setup` | An administrator creates missing channels, roles and the registration panel |
| `/raid_create` | Swamp Council or Raid Leader schedules a raid with a UTC start time and capacity |
| `/raid_roster` | Returns the current roster privately |
| `/raid_cancel` | Cancels a raid for an authorized officer |

Discord displays times in each member's time zone. Each account has one main character profile. Officer roles require manual assignment.
