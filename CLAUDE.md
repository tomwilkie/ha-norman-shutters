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

After merging to `main`, install the latest version into the running HA instance via the MCP `update.install` service. You must pass the full (long) git SHA of the commit you want to install:

```
mcp__home-assistant__ha_call_service(
    domain="update",
    service="install",
    entity_id="update.norman_shutters_update",
    data={"version": "<full-git-sha>"},
    wait=False,
)
```

The full SHA can be obtained with `git rev-parse HEAD` (or `git rev-parse <branch>`). The entity ID is `update.norman_shutters_update`. HA will need a restart after installation for the new integration code to take effect.

Once installed, restart HA:

```
mcp__home-assistant__ha_call_service(
    domain="homeassistant",
    service="restart",
    wait=False,
)
```
