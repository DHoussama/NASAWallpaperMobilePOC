# Experimental adapters

Opt-in templates for a suitable consuming app—not NASA tests. Excluded from
normal discovery. Supply `APP_ID` and the parameters below through `runFlow.env`
or CLI `-e KEY=value`. Use disposable installs.

**Status:** syntax-checked on Maestro 2.13.0; five invalid-input checks pass on
each platform. Successful keyboard/permission behavior is **not device-validated**.

## Keyboard

[Keyboard.yaml](Keyboard.yaml) requires:
- `TEXT_FIELD_ID`, `KEYBOARD_DISMISS_MODE`: `native` or `tap`.
- `KEYBOARD_DISMISS_TARGET_ID`: required for `tap`; safe, non-destructive control.
- `AFTER_KEYBOARD_ACTION_ID`, `AFTER_KEYBOARD_RESULT_ID`: action obstructed by
  the keyboard and its expected result.

The software keyboard must be open. `native` uses Maestro `hideKeyboard`:
Android uses Back (can navigate away if no keyboard); iOS uses gestures.
No fallback is attempted. Caller verifies the next interaction and screen state;
a visible background element alone does not prove dismissal.

## Permission setup

[PermissionState.yaml](PermissionState.yaml) requires:
- `PERMISSION`: `camera`, `microphone`, `location`, or `notifications`.
- `PERMISSION_STATE`: `allow` or `deny`.
- `PERMISSION_FEATURE_ID`, `PERMISSION_EXPECTED_STATE_ID`: trigger/result controls.

Calls Maestro `setPermissions`, one permission at a time. No grant-all, implicit
reset, custom permissions or granular iOS states. **Launch first:** a later
default `launchApp` may overwrite settings. Caller handles lifecycle changes
and verifies the app observed the state. iOS notifications may involve Maestro
accepting a prompt, not a silent grant. Setup does not test user dialog choices.

## Permission prompt

[PermissionPrompt.yaml](PermissionPrompt.yaml) **clears app data**, sets camera
to `unset` at launch, and triggers `CAMERA_REQUEST_ID`. Other permissions retain
Maestro defaults. App permission declarations/usage descriptions are required;
a fresh install may be needed to reproduce first-use behavior.

| Required parameter | Purpose |
| --- | --- |
| `PERMISSION_PROMPT_TEXT` | Specific prompt-text regex |
| `ANDROID_PERMISSION_BUTTON_ID` | Android-only button resource-ID regex |
| `IOS_PERMISSION_BUTTON_TEXT` | iOS-only localized button-text regex |
| `PERMISSION_RESULT_ID` | App state distinguishing the chosen allow/deny outcome |

Inspect selectors on each OS/locale; escape regex punctuation. No broad Allow
matches or universal label defaults. The helper requires the prompt, taps the
configured button, verifies dismissal and asserts the result. Missing controls
fail; multiple dialogs require separate calls.

## Guard checks

From the repository root:

```sh
python3 tools/check_adapter_guards.py --app-id YOUR_APP_ID --android SERIAL --ios UDID
```

Either device is optional. Requires Maestro/JDK, booted devices and an installed
app. Five expected assertion failures per device count as passes; infrastructure
errors do not. Artifacts stay under `artifacts/maestro`. These are **negative
input checks**, not functional acceptance tests.

Sources: [keyboard](https://docs.maestro.dev/reference/commands-available/hidekeyboard.md),
[permissions](https://docs.maestro.dev/maestro-flows/flow-control-and-logic/permissions.md).