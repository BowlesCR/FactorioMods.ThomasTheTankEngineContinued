# Thomas the Tank Engine (Continued)

A Factorio mod (2.1, 2.0 and 1.1) that plays the Thomas the Tank Engine theme when a player is killed by a train.

Source: https://github.com/BowlesCR/FactorioMods.ThomasTheTankEngineContinued

## Lineage / credits
- [Thomas the Tank Engine](https://mods.factorio.com/mod/thomas-the-tank-engine) by drearyplane8: the original (Factorio 1.1), GPLv3
- [Thomas the Tank Engine Fixed](https://mods.factorio.com/mod/thomas-the-tank-engine-fixed) by sOvr9000, GPLv3
- [Thomas the Tank Engine Bass Boosted](https://mods.factorio.com/mod/thomas-the-tank-engine-bass-boosted) by eggsnham07, MIT
- [Thomas the Tank Engine Improved](https://mods.factorio.com/mod/factorio2-thomas-the-tank-engine) by ToBoNaToR (Factorio 2.0, v0.3.2): this fork's direct parent, GPLv3

## License
GNU GPLv3 (see `LICENSE`). See `THIRD-PARTY-NOTICES.md` for the MIT-licensed parts.

## Versioning
Mod versions are `<factorio major>.<factorio minor>.<revision>`, e.g. `2.1.0`, `2.0.0`, `1.1.0`.
`src/info.json` holds the 2.1 version. Bump only its last number for a new release.

## Setup
The build and upload scripts need Python 3.15+ and [Poetry](https://python-poetry.org/):

    poetry install

Run the commands below inside the Poetry environment (`poetry run ...`, or PyCharm's interpreter).
Code is formatted with `black .`.

## Build
    python build.py
This writes one zip per supported Factorio version to `dist/`, e.g.
`dist/thomas-the-tank-engine-continued_2.0.0.zip`. Upload each zip to the mod portal as its own release.

## Upload to the mod portal
    python upload.py          # build and show the plan (dry run)
    python upload.py --yes    # build and upload
This needs an API key with the "ModPortal: Upload Mods" usage from https://factorio.com/profile,
set as `FACTORIO_API_KEY`. Releases are uploaded oldest Factorio version first, so the newest one
is the portal's "Latest Version". Versions that are already on the portal are skipped.

### From GitHub Actions
Run the **CI** workflow manually (Actions → CI → Run workflow):
1. **build** checks formatting, builds the zips, prints the upload plan, and attaches each zip to the run
   as its own artifact (the plain mod zip, not wrapped in another zip).
2. **upload** runs in the `factorio_modportal` environment, so it waits for approval. It then uploads
   exactly the zips from step 1 using the `FACTORIO_API_KEY` secret. Tick **dry-run** to skip this job.
