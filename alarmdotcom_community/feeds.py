"""Create notifications without copying user text or diagnostics."""

import re
from urllib.parse import quote


def events(repo, feed, items, mirror=False):
    for item in reversed(items):
        if feed == "releases":
            tag = item["tag_name"]
            if item.get("draft") or not re.fullmatch(
                r"[A-Za-z0-9_][A-Za-z0-9_./+-]{0,120}", tag
            ):
                continue
            beta = item["prerelease"] or bool(re.search(r"b\d+$", tag))
            route = "beta" if beta else "stable"
            key = (
                route
                + "/"
                + (re.sub(r"^v(?=[0-9])", "", tag) if mirror else repo + "/" + tag)
            )
            yield (
                key,
                route,
                f"{repo} · {route} `{tag}`\n<https://github.com/{repo}/releases/tag/{quote(tag, safe='')}>",
            )
        else:
            number = int(item["number"])
            pr = "pull_request" in item
            kind = "PR" if pr else "Issue"
            path = "pull" if pr else "issues"
            state = (
                "merged"
                if (item.get("pull_request") or {}).get("merged_at")
                else item["state"]
            )
            yield (
                f"{repo}/{number}/{item['updated_at']}",
                "updates",
                f"{repo} · {kind} #{number} · {state} · {int(item['comments'])} comments\n"
                f"<https://github.com/{repo}/{path}/{number}>",
            )


async def deliver(db, source, rows, send):
    db.execute("CREATE TABLE IF NOT EXISTS seen (key TEXT PRIMARY KEY)")

    def known(key):
        return db.execute("SELECT 1 FROM seen WHERE key=?", (key,)).fetchone()

    def remember(key):
        with db:
            db.execute("INSERT OR IGNORE INTO seen VALUES (?)", (key,))

    first = not known(source)
    for key, route, message in rows:
        if known(key):
            continue
        if not first:
            await send(route, message)
        remember(key)
    remember(source)
