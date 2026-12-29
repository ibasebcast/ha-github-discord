import sqlite3
from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock

from feeds import deliver, events

REPOS = ("example/project", "example/mirror")


class Tests(IsolatedAsyncioTestCase):
    def test_beta(self):
        self.assertEqual(
            next(
                events(
                    REPOS[0],
                    "releases",
                    [dict(tag_name="v2026.12.29b1", prerelease=True)],
                )
            )[1],
            "beta",
        )

    def test_updates(self):
        row = dict(
            number=1, updated_at="now", state="open", comments=1, title="@everyone"
        )
        msg = next(events(REPOS[0], "issues", [row]))[2]
        self.assertIn("Issue #1", msg)
        self.assertNotIn("@everyone", msg)

    async def test_baseline_and_mirrors(self):
        db = sqlite3.connect(":memory:")
        send = AsyncMock()
        for repo in REPOS:
            await deliver(db, repo, [("old", "beta", "old")], send)
        for repo in REPOS:
            await deliver(db, repo, [("new", "stable", "new")], send)
        send.assert_awaited_once_with("stable", "new")
        db.close()


from types import SimpleNamespace as Obj

from settings import configure


class ConfigurationTests(IsolatedAsyncioTestCase):
    def setUp(self):
        self.options = dict(
            server_id="",
            live=False,
            stable_channel="news",
            beta_channel="2",
            updates_channel="github",
        )
        self.guild = Obj(
            name="My server",
            id=123,
            me=Obj(guild_permissions=Obj(administrator=False)),
            text_channels=[
                Obj(
                    id=i,
                    name=name,
                    permissions_for=lambda _: Obj(
                        view_channel=True, send_messages=True
                    ),
                )
                for i, name in enumerate(["news", "beta", "github"], 1)
            ],
        )

    def test_preview(self):
        self.assertEqual(
            configure(self.options, [self.guild])[1], dict(stable=1, beta=2, updates=3)
        )

    def test_no_live_without_id(self):
        with self.assertRaises(ValueError):
            configure(dict(self.options, live=True), [self.guild])

    def test_wrong_server(self):
        with self.assertRaises(ValueError):
            configure(dict(self.options, server_id="999"), [self.guild])

    def test_reject_admin(self):
        self.guild.me.guild_permissions.administrator = True
        with self.assertRaises(ValueError):
            configure(self.options, [self.guild])

    def test_no_write(self):
        self.guild.text_channels[0].permissions_for = lambda _: Obj(
            view_channel=True, send_messages=False
        )
        with self.assertRaises(ValueError):
            configure(self.options, [self.guild])

    def test_live(self):
        self.assertEqual(
            configure(dict(self.options, live=True, server_id="123"), [self.guild])[1][
                "beta"
            ],
            2,
        )


from settings import check_app, sources


class GenericTests(IsolatedAsyncioTestCase):
    def test_repos(self):
        self.assertEqual(
            sources(
                dict(
                    repositories="Team/Test, team/test, Team/Other", interval_minutes=10
                )
            ),
            ["team/test", "team/other"],
        )

    def test_bad_sources(self):
        for invalid in ("", "https://example.com", "a/..", "a/b?token", "a/b,c/d,e/f"):
            with self.assertRaises(ValueError):
                sources(dict(repositories=invalid, interval_minutes=5))

    def test_application_id(self):
        check_app({}, 123)
        check_app({"application_id": "123"}, 123)
        with self.assertRaises(ValueError):
            check_app({"application_id": "124"}, 123)

    def test_tag_scope(self):
        def keys(mirror):
            return {
                next(
                    events(
                        repo,
                        "releases",
                        [dict(tag_name="v1.0", prerelease=False)],
                        mirror,
                    )
                )[0]
                for repo in REPOS
            }

        self.assertEqual(len(keys(False)), 2)
        self.assertEqual(len(keys(True)), 1)

    def test_multi_guild_preview(self):
        with self.assertRaises(ValueError):
            configure(dict(server_id="", live=False), [Obj(id=1), Obj(id=2)])

    def test_release_url(self):
        row = next(
            events(
                "team/project",
                "releases",
                [dict(tag_name="build/1+linux", prerelease=True)],
            )
        )
        self.assertIn("build%2F1%2Blinux", row[2])
        self.assertIn("team/project", row[2])
