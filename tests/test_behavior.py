import os
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch


class RaidTests(TestCase):
    def test_registration_and_storage(self):
        with (
            TemporaryDirectory() as folder,
            patch.dict(
                os.environ,
                DISCORD_TOKEN="offline",
                GUILD_ID="123",
                DATABASE_PATH=folder + "/test.db",
            ),
        ):
            from raids import storage
            from raids.__main__ import bot
            from raids.settings import GUILD

            names = {cmd.name for cmd in bot.tree.get_commands(guild=GUILD)}
            self.assertEqual(
                names,
                {
                    "swamp_setup",
                    "post_rules",
                    "raid_create",
                    "raid_roster",
                    "raid_cancel",
                },
            )
            with patch.object(storage, "DB", folder + "/test.db"):
                storage.init_db()
                self.assertIsNone(storage.get_raid(1))
                self.assertEqual(storage.get_signups(1), [])
