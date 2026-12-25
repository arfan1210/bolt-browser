# Arena beta APKs

The workflow at `.github/workflows/arena-beta-apk.yml` is scoped to
`arena/92905aa3-bolt-browser`. It runs the Arena visual regression gate,
the pinned beta57 regression gate, Android unit tests, and a signed release
build. Ordinary manual dispatch remains available: use
`publish_release=false` for verification and `true` only for a reviewed
release.

Beta 60 has a one-shot push trigger guarded by the exact final commit-message
prefix `[arena-beta-60-release]`. That single commit runs the same checks
and publishes `arena-beta-60`; ordinary pushes do not publish. Future beta
releases should use manual workflow dispatch again.

The Arena flavor uses application ID `com.bolt.browser.arena` and the
launcher label “Bolt Browser Arena”, so it can be installed and run beside the
official `com.bolt.browser` app. Its data and settings are separate.

Each CI run creates a new temporary signing key on its hosted runner. The
keystore and password are never committed or uploaded; only the signed APK is
attached to the prerelease. Since the signing identity changes every run, a
new APK cannot update the prior Arena beta. Uninstall **Bolt Browser Arena**
before installing its next build; that removes Arena's local app data but does
not affect the stable Bolt install.
