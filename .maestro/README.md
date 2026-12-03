# Shared Android/iOS tests

Six shared Maestro scenarios cover feed, details, Back, bookmarks, calendar and
About. Common helpers isolate platform differences; no duplicated platform suites.

## Run

Install [mobile Maestro](https://docs.maestro.dev/getting-started/installing-maestro)
and JDK 17. Build/install both apps and boot the emulator/simulator. On macOS,
`DEVELOPER_DIR` must select full Xcode.

**Disposable installs only:** tests clear bookmarks/preferences. Exported Android
images may survive resets.

```sh
python3 tools/run_maestro.py --android emulator-5554 --ios YOUR_SIMULATOR_UDID
```

Add `--repeat 2` for two runs per platform. Reports/screenshots are saved under
`artifacts/maestro/<timestamp>/<platform>-<iteration>/` (gitignored).

Direct execution: `maestro --udid DEVICE_ID test .maestro`. Filter using
`--include-tags smoke`, `bookmarks`, or `navigation`.

## Helpers

| Helper | Contract |
| --- | --- |
| `GoBack` | Requires `APP_ID`; iOS also needs `IOS_BACK_ID`. Android uses system Back; iOS taps the supplied control. No keyboard/modal may intercept it. Caller asserts destination. |
| `DismissKeyboard` | Experimental: explicit native dismissal or configured safe tap. |
| `SetPermission` | Experimental: explicit allow/deny for one supported permission. |
| `RespondToPermissionPrompt` | Experimental: configured platform selectors and expected app result. |

NASA uses iOS `BackButton`, verified locally—not a universal selector.
Launch/data helpers remain NASA-specific; this is not a packaged library.
See [adapter parameters and examples](AdapterExamples/README.md). Examples are
opt-in and excluded from normal suite discovery.

Shared accessibility IDs: `wallpaper-card-YYYY-MM-DD`, `wallpaper-title`,
`wallpaper-date`, `bookmark-add`, `bookmark-remove`, `calendar-random`.

## Validation and limits

Maestro 2.13.0 / JDK 17; run `20261201T191144Z`:

| Platform | NASA suite |
| --- | --- |
| Android API 33 ARM64 | 6/6 passed |
| iOS 27.2 ARM64 | 6/6 passed |

All 20 YAML files pass syntax checks; 10 negative input checks pass across both
platforms. **New keyboard/permission success paths are not device-validated.**

```sh
maestro check-syntax .maestro/*Tests/*.yaml .maestro/CommonFlows/*.yaml .maestro/CommonFlows/android/*.yaml .maestro/CommonFlows/ios/*.yaml .maestro/AdapterExamples/*.yaml
```

Results are local regression evidence, not reliability/performance benchmarks.
Native date dialogs, OS sharing, wallpaper assignment and external links are
not covered. Calendar random checks valid content, not a changed date; feed
scroll does not verify pagination boundaries.

## Maestro Cloud

GitHub Actions build Android/iOS and upload the same `.maestro` suite on pushes
to `main`, same-repository PRs, or manual dispatch. Jobs wait for Cloud results;
fork PRs are excluded because credentials are unavailable.

- Secret: `MAESTRO_CLOUD_API_KEY`; variable: `MAESTRO_PROJECT_ID`.
- Android uploads the debug APK; iOS uploads the x86_64 simulator app bundle.
- Each job only prepares/builds the app and runs the official Maestro task.
	Results are in Maestro Cloud and action logs; no separate artifacts are uploaded.
	Platform-prefixed branches keep uploads separate.
- A Maestro Cloud plan is required. Cloud success is not claimed until verified.

Azure integration is deferred.