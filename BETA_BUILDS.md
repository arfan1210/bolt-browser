# Arena beta APKs

The workflow at `.github/workflows/arena-beta-apk.yml` is deliberately scoped
to `arena/92905aa3-bolt-browser`. A push to that branch runs the beta57
regression gate, the Android unit tests, and a signed release build, then
publishes the APK as a GitHub prerelease tagged `arena-beta-<run number>`.
It does not run for `main` or other branches. A manual run is available from
GitHub Actions, but the workflow still checks that it is running on the Arena
branch.

The Arena flavor uses application ID `com.bolt.browser.arena` and the
launcher label “Bolt Browser Arena”, so it can be installed and run beside
the official `com.bolt.browser` app. Its data and settings are separate.

Each CI run creates a new temporary signing key on its hosted runner. The
keystore and password are never committed or uploaded; only the signed APK is
attached to the prerelease. Since the signing identity changes every run, a
new APK cannot update the prior Arena beta. Uninstall **Bolt Browser Arena**
before installing its next build; that removes Arena's local app data but
does not affect the stable Bolt install.
