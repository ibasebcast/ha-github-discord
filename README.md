# GitHub to Discord for Home Assistant

Send public GitHub updates to a Discord server from Home Assistant OS. Choose separate text channels for stable releases, pre-releases, and issue or pull request updates. Start in preview mode to review the destinations without posting.

## Install

In Home Assistant, open **Settings → Apps → Install app → ⋮ → Repositories**. Add this repository's HTTPS URL, refresh the store, then install **GitHub to Discord**. Use the repository root, without a branch or folder suffix.

For a local installation, download the latest successful **github-discord-local** artifact from Actions, extract the folder into the Home Assistant addons share and refresh the store. The internal folder and slug retain the original name for compatibility.

[Configuration, permissions and migration guide](alarmdotcom_community/DOCS.md)

## What gets posted

| Channel | Example |
| --- | --- |
| Stable | owner/project · stable v1.2.0 and a release link |
| Beta | owner/project · beta v1.3.0b1 and a release link |
| Updates | owner/project · PR #42 · merged · 3 comments and a link |

Use `/support` and `/releases` for private replies with links to the configured projects. The app reads public GitHub metadata without GitHub credentials. It never forwards issue bodies, comments or titles. It needs no Home Assistant API access.

## Development

Run `python -m unittest discover -s alarmdotcom_community` from the repository root. GitHub Actions builds the app, runs offline tests in the container and checks that both commands load. Live bot credentials are never required by CI.
