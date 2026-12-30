# Contributing to Chapter Notify

Bug reports, ideas and pull requests are welcome. This project is maintained in spare time, so a reply can take a while.

- **Found a bug or have an idea?** [Open an issue](https://github.com/Rouzax/service.chapternotify/issues/new/choose) and fill in the form.
- **Want to change code?** Open an issue first, keep the pull request to one fix or feature, and try the change in Kodi. The tests cannot check how the overlay looks.

## Development setup

You need Python 3.11 or newer. Code must run on Python 3.11, the version Kodi 21 bundles. There is no build step: link or copy the repository folder into Kodi's `addons` folder to run it.

```bash
# Install the pinned dev tools
pip install -r requirements-dev.txt

# Run the checks on every commit, and the tests on every push
pre-commit install && pre-commit install --hook-type pre-push
```

To run everything by hand:

```bash
pre-commit run --all-files                          # ruff, pyflakes, pyright, vulture
pre-commit run --hook-stage pre-push --all-files    # also runs the tests
```

Every pull request runs the same checks on GitHub, plus Kodi's own add-on checker and a coverage floor. The floor is `fail_under` in `pyproject.toml`: raise it when a change earns more coverage, never lower it to make a run pass.

## Rules the tests enforce

- `<news>` in `addon.xml` stays within 1500 characters, Kodi's limit. Remove the oldest version when adding a new one.
- A look (`resources/look/`) is a `look.json` plus the images it names. A wrong value or a missing image is an error, not a warning.
- Colours in a look are ARGB values under a name in `colors`, or one of the theme colours.
- The names that other add-ons and skins use (the request, `look.json` and the `ChapterNotify.*` properties) are [documented](https://rouzax.github.io/service.chapternotify/developers/). Within interface 1 none of them is removed or gets another meaning.
- The examples in `docs/examples/` are loaded by the tests, because makers copy them.

## Issue labels and milestones

Labels say what an issue is or what it is waiting on. `needs-info` waits on the reporter; `needs-upstream` waits on Kodi or a skin.

Milestones say when it is expected to ship. **Next** is planned for the coming release; at release it is renamed to that version and closed, and a new Next is opened. **Later** is accepted but not planned for a particular release.

The label list lives in [.github/sync-labels.sh](.github/sync-labels.sh). Change labels there and run `bash .github/sync-labels.sh`, rather than editing them on GitHub.
