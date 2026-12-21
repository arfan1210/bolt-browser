# Arena beta APKs

The workflow at `.github/workflows/arena-beta-apk.yml` is deliberately scoped
to `arena/92905aa3-bolt-browser`. A push to that branch runs the beta57
regression gate, the Android unit tests, and a signed release build, then
publishes the APK as a GitHub prerelease tagged `arena-beta-<run number>`.
It does not run for `main` or other branches. A manual run is available from
GitHub Actions, but the workflow still checks that it is running on the Arena
branch.

Each CI run creates a new temporary signing key on its hosted runner. The
keystore and password are never committed or uploaded; only the signed APK is
attached to the prerelease. Because the signing identity changes every run,
Android will not install a new CI beta over the official app or a previous CI
beta. Uninstall the existing Bolt app before installing a fresh beta; that
also removes its local app data, so export anything you need first.
