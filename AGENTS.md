## Commands

- Generate every mark, PNG and `preview.png` in the container image of `.devcontainer/` (linux/amd64, pinned font and render tools), as README.md, Change a mark, says: `podman build --platform linux/amd64 -t landinhaus-brand .devcontainer`, then `podman run --rm --platform linux/amd64 --userns=keep-id -v "$PWD":/w:Z -w /w landinhaus-brand python3 generate.py`. Outside that image the PNG files do not come out byte-identical. On an arm64 host, `devcontainer up` fails: it pulls the pinned base image without `--platform`.
- Changed-files check, before every push: `typos`, and `actionlint` when a file under `.github/workflows/` changed. After a change to `generate.py`, also generate as above and check that `git status` shows only the intended files. CI (`.github/workflows/ci.yml`) runs the shared gates of LandinHaus/workflows.

<!-- cedarloom start -->
- Before changing this repository, working on its issues or pull requests, or researching two or more items: load `cl-workflow:workflow` when the cl-workflow plugin is installed, except `/cl-workflow:lite`, whose gate loads it.
- The risk class of a change sets the workflow depth, the review loop and the model; the workflow skill holds the mapping. Repo rules in `AGENTS.md` names what is critical or elevated here beyond the generic classes.
- Open questions go, with your recommendations, where the task brief sends them, else into one issue per task in the issue tracker the project names, else the report. Only while the user allows terminal questions, ask with the question tool (Claude Code: `AskUserQuestion`) instead: one decision per question, related ones in one call.
- Before every push, after your last edit: run the changed-files check that Commands names. Never use `--no-verify`.
- main stays releasable. A red main is fixed before anything else merges.
- Name in one line of the report what you left out as speculative.
- A new dependency needs recent releases and a size that fits, and the pull request names it and why; a few own lines beat one.
- Code your change writes keeps the repository's layers (imports point down, never up), clear module boundaries and interfaces, one source of truth, and names and structure a reader follows without the history. Code that gets a test takes the time, randomness and I/O it uses as parameters.
- Dead code or a structural problem found outside the task becomes, only where the task brief allows issues, an issue whose text holds "maintenance pass", in the tracker the project names unless an open issue there already names it; otherwise a line in the report.
- Tests follow the Tests section of `AGENTS.md`.
- UI code follows the styleguide and tokens that Pointers links: use a token wherever one covers the role.
- Every change considers the targets under Every change considers. Before changing an area with a footgun doc, read that doc.
<!-- cedarloom end -->

## Repo rules

- The artwork (`landinhaus/`, `buildguide/`, `ownpulse/`, `workflows/`, `preview.png`) and `generate.py` carry `LicenseRef-Brand`, not an open license (`REUSE.toml`). A new artwork folder gets its own annotation there.

## Every change considers

- Each mark at 16 and 32 px, on light and dark backgrounds (`preview.png`).
- The consumers that load the files by URL from `main`: the READMEs, sites and social previews of the LandinHaus repositories. Renaming or moving a file breaks them.

## Pointers

- [README.md](README.md): the marks, the files of each folder and the license table.
- [docs/agents/bots.md](docs/agents/bots.md): the bots that work this repository's labeled issues.
- Commit subjects and pull request titles follow [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/), as the history does.
