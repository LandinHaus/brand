# LandinHaus brand

Logos and wordmarks of LandinHaus and its projects, with the script that generates them. A site installs them as the npm package `@landinhaus/brand` at an exact version, with npm or pnpm alike:

```sh
npm install --save-exact @landinhaus/brand@<version>
```

Each release publishes that version to npm with provenance (`.github/workflows/release.yml`). The owner publishes the package's first version by hand, from a clone of its release tag: `npm publish --access public --provenance=false`, since provenance comes only from CI. Until then the job skips the package with a warning.

It exports each logo folder, as in `@landinhaus/brand/buildguide/buildguide-light.svg`. A README or social preview links the file on `main`.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="landinhaus/landinhaus-dark.svg">
  <img src="landinhaus/landinhaus-light.svg" width="400" alt="LandinHaus">
</picture>

## Logos

Every mark is the same solid house with one glyph cut out of it, so it stays readable at 16 px. The marks are one color (`currentColor` in the icon SVGs), so they work on light and dark backgrounds.

| Icon | Folder | Mark |
|---|---|---|
| <img src="landinhaus/landinhaus-icon-1024.png" width="48" alt=""> | `landinhaus/` | the family: the L of Landin |
| <img src="buildguide/buildguide-icon-1024.png" width="48" alt=""> | `buildguide/` | a page with a folded corner |
| <img src="workflows/workflows-icon-1024.png" width="48" alt=""> | `workflows/` | two jobs joined by an edge |

Each folder holds:

- `<name>-icon.svg`: the mark alone, square, in `currentColor`.
- `<name>-icon-1024.png`: the white mark on black, for avatars.
- `<name>-favicon-32.png`: the same at 32 px, for a site favicon; browsers that take SVG favicons can use `<name>-icon.svg`.
- `<name>-light.svg`, `<name>-dark.svg`: the wordmark for light and dark backgrounds. Project wordmarks carry "LandinHaus" small above the project name.
- `<name>-light-1280x640.png`, `<name>-dark-1280x640.png`: the wordmark on white and on black; the dark one is the GitHub social preview.

## Preview

Each icon at 16, 32, 64 and 128 px, then its wordmark, on a light and a dark background:

![Preview of every icon and wordmark](preview.png)

## Change a mark

Edit `generate.py` and run it in the dev container (`.devcontainer/`), which pins the font and the render tools so the PNG files come out byte-identical:

```sh
podman build --platform linux/amd64 -t landinhaus-brand .devcontainer
podman run --rm --platform linux/amd64 --userns=keep-id -v "$PWD":/w:Z -w /w landinhaus-brand python3 generate.py
```

Check `preview.png` at 16 and 32 px in both schemes, then commit the generated files with the script change.

## License

The repository follows the [REUSE](https://reuse.software/) specification: `REUSE.toml` gives the license of every file and `LICENSES/` holds the texts.

| Files | License |
|---|---|
| Docs and the dev container | MIT |
| Names and logos: the artwork in `landinhaus/`, `buildguide/` and `workflows/`, `preview.png`, and `generate.py`, which embeds the logo geometry | no open license: `LicenseRef-Brand` lets you show the unmodified logo to refer to the project |
