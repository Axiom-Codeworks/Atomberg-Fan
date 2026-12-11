# driver-fan

## What this is
Control4 DriverWorks (IP) driver for Atomberg smart fans (Efficio / Studio / Renesa, Comfort category, fan proxy binding `5001`).
Two-way LAN control: JSON over UDP `5600`, state broadcasts on UDP `5625` (power, speed 1-6, LED, live status); see `README.md` and the driver docs block.

## Layout
- `build/` — shipped packaged driver (`build/v1/encrypted/Atomberg_Fan.c4z`).
- `Documentation/` — architecture index (`architecture/codebase-graph.json`); `generator/` — codebase-graph builder (`project_graph.py` per `graph.config.json`).
- `driver_packager/` — vendored Driver Packager (`dp3` maintained); see its `README.md`.
- `tests/` — stdlib package test (`test_c4z.py`); `ci/` — affected-tests selector (`affected.sh`, `tests.map`).
- `.github/` — CI graph-freshness gate plus local mirror test.

## Test
```sh
ci/affected.sh --lint
ci/affected.sh --all
ci/affected.sh <range>
ci/affected.sh --list <range>
bash .github/tests/test-graph-freshness.sh
```

## Graph
```sh
python3 generator/project_graph.py build --root . --project driver-fan --config graph.config.json --out Documentation/architecture/codebase-graph.json
```
Rebuild the graph and commit it with any change to tracked sources.

## Rules
- Commit only, on the task branch.
- Secrets names only; never print secret values.
- Stop and ask before touching a file not listed, or deleting any file.

## Release
- Ship `build/v1/encrypted/Atomberg_Fan.c4z`; the `driver.xml` version must match the `build/vN` folder.
- Package with `python3 driver_packager/dp3/driverpackager.py -v ./ <dstdir> <manifest>`.
- Packager variants/flags and the GitHub Action inputs are documented in `README.md` / `driver_packager/README.md`.

## Protected paths
- `.github/` and `ci/` are protected; change them only when the task lists them.
