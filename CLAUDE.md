# Norman Shutters HA Integration

## After every change

Always run the following before finishing:

```bash
make all
```

This runs lint, format checks, and tests: `ruff check .`, `ruff format --check .` and `pytest`, the same commands CI runs. The Makefile creates the venv with `uv` and installs `requirements_test.txt` automatically, so you need `uv` installed. Fix any errors or failures before considering the task complete.

## Pull requests and releases

`main` is protected, so every change goes through a pull request, which is squash-merged with its title as the commit message. Titles are Conventional Commits, for example `fix(cover): stop polling a removed window` or `ci: pin ruff`; `pr-title.yml` rejects any other form.

release-please (`release.yml`) makes the releases. Don't bump `version` in `manifest.json` or push tags by hand. When a `fix` or `feat` merges, it opens or updates a release pull request that bumps the version and adds to `CHANGELOG.md`, and merges it once its checks pass. That merge tags `v<version>` and publishes the GitHub release, which HACS offers as the update. `chore`, `ci`, `docs`, `test`, `build` and `refactor` don't release. Renovate types `pynormanshutters` updates `fix(deps)` and everything else `chore(deps)`.

## Deploying to Home Assistant

Home Assistant gets releases, not commits: deploy after release-please has published one (see above), not straight after a merge. Install it through HACS with the MCP `update.install` service. With no `version`, it installs the entity's `latest_version`, the newest release:

```
mcp__home-assistant__ha_call_service(
    domain="update",
    service="install",
    entity_id="update.norman_shutters_update",
    wait=False,
)
```

To install a particular release, pass its tag as `data={"version": "v1.0.1"}`. Check the entity's `latest_version` first: HACS refreshes repository information periodically, and until it has seen the new release, `latest_version` still shows the previous one (or, before the first release, a commit SHA).

HA needs a restart after installation for the new integration code to take effect:

```
mcp__home-assistant__ha_call_service(
    domain="homeassistant",
    service="restart",
    wait=False,
)
```
