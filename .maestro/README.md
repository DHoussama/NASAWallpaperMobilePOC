# Write once, run on Android and iOS

Tested with the **mobile-dev-inc Maestro CLI 2.13.0**, JDK 17, Android 13
(API 33, ARM64 Pixel 6), and iOS 27.2 (iPhone 18 Pro simulator).
The Homebrew cask named `maestro` is an unrelated product; use the mobile
Maestro distribution linked from https://docs.maestro.dev/getting-started/installing-maestro.

## Layout

The architecture follows the existing feature-tests/CommonFlows convention.
Only the six feature files are discovered by `config.yaml`; CommonFlows are helpers.

- `CommonFlows/`: clean launch, first-card navigation, navigation-reset relaunch,
  and a parameterized GoBack facade with `android/` and `ios/` adapters.
- `WallpaperTests/`: feed rendering/navigation/scroll, detail content, and back navigation.
- `BookmarkTests/`: save, relaunch persistence, saved detail, remove, empty bookmarks.
- `CalendarTests/`: calendar content and random wallpaper action.
- `SettingsTests/`: settings → About → licenses entry → back to settings.

No private business flows or credentials were copied into this repository.
No duplicated platform suites, coordinates, or fixed sleeps are needed.
Platform conditions are isolated in the GoBack facade, not the business scenarios.
The About selector accepts the existing labels `About` and `About app`.
Native date picker dialogs, OS sharing, wallpaper assignment, and external links
are outside this initial suite's coverage. Calendar random asserts valid content,
not an exact date or guaranteed date change. Feed scroll is not a pagination-boundary test.

## Prerequisites and execution

Build/install the latest Android and iOS apps and boot both test devices first.
Make the mobile `maestro` executable and JDK 17 available; on macOS, ensure
`DEVELOPER_DIR` selects full Xcode. Android uses `adb` serials; iOS uses simulator UDIDs.

**Destructive test setup:** every feature flow uses `launchApp.clearState: true`,
resetting the app's local bookmarks/preferences. Use disposable test installs.
Android's exported/downloaded images may remain outside app data after resets.

Run the identical suite on both devices from the repository root:

```sh
python3 tools/run_maestro.py --android emulator-5554 --ios YOUR_SIMULATOR_UDID
```

Use `--repeat 2` for two executions **per platform**. The default runs once on
Android and once on iOS (write once, run twice). A failing platform does not prevent
execution on the other; the runner exits nonzero if any run fails.

Manual execution also uses the exact same suite directory:

```sh
maestro --udid YOUR_DEVICE_ID test .maestro
```

Filter with `--include-tags smoke`, `--include-tags bookmarks`, or
`--include-tags navigation` (the dedicated wallpaper navigation test). Validate flow
syntax with `maestro check-syntax .maestro/*Tests/*.yaml .maestro/CommonFlows/*.yaml .maestro/CommonFlows/android/*.yaml .maestro/CommonFlows/ios/*.yaml`.

## Platform adapter contract: GoBack

Business scenarios call `CommonFlows/GoBack.yaml` using `runFlow.env`:

- `APP_ID` (required): consuming application's bundle/package identifier.
- `IOS_BACK_ID` (required on iOS): resource/accessibility ID of the visible back control.
	NASA Wallpapers currently exposes SwiftUI's native `BackButton` identifier,
	verified on the simulator in both wallpaper details and About. This is not a
	universal identifier guaranteed for other apps or OS versions.

Precondition: a pushed screen is open, without a keyboard or modal intercepting
navigation. Android invokes system `back`; iOS asserts and taps the supplied ID.
No optional taps, swipe fallbacks, relaunches, or silent recovery are used.
The caller must assert the expected destination; the adapter cannot infer it.
Custom iOS controls must expose a suitable ID or use an app-specific adapter.
Only Android and iOS are supported; no Web behavior is defined.

`BackNavigationTest` verifies the original card reappears, details disappear, and
the card can be opened again. `AboutTest` verifies return to settings. Bookmark
relaunch steps remain unchanged because they test storage persistence, not Back.
Existing launch/data helpers remain NASA-specific; only the GoBack adapters are
parameterized for reuse at this stage. This is not yet a separately packaged library.

## Accessibility contract

Android Compose test tags are exported as resource IDs; SwiftUI exposes matching
accessibility identifiers. IDs identify actions/content without replacing labels:

- `wallpaper-card-YYYY-MM-DD`: feed and bookmark card, selected by date.
- `wallpaper-title`, `wallpaper-date`: actual detail fields.
- `bookmark-add`, `bookmark-remove`: current action/state.
- `calendar-random`: random wallpaper button.

The bookmark test copies the displayed date instead of hard-coding today's date.
Assertions wait for observed UI state; no JavaScript host dates are assumed.
The offline fixture catalog supplies repeatable artwork for every valid date.

## Evidence and limits

The runner writes separate JUnit reports and Maestro artifacts under
`artifacts/maestro/<UTC timestamp>/<platform>-<iteration>/` (gitignored).
Screenshots are requested in each journey and stored by Maestro in that run's
artifact tree. Reports measure complete flow execution, not raw app performance.

Latest validation run `20261201T182051Z`:

| Target | Result | Approximate suite duration |
| --- | --- | --- |
| Android API 33 ARM64 | 6/6 passed | 63 s |
| iOS 27.2 ARM64 | 6/6 passed | 119 s |

All 12 YAML files also passed Maestro syntax checking. These are local
smoke/regression results, not a flakiness or performance benchmark.
The first adapter validation run (`20261201T181414Z`) passed iOS 6/6 but failed
three Android detail journeys before reaching Back. Device logs showed month 13:
the existing Android detail date conversion added one to an ISO month. It was
replaced with `LocalDate.parse`, then Android was rebuilt/reinstalled before the
successful two-platform run above. Failure artifacts were retained.
An earlier iOS development run failed on `About app` vs `About`; the shared
selector was corrected before the final two-platform run. No cloud/CI run is
claimed. Existing GitHub workflows are legacy and have not been updated here.