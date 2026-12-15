<div align="center">

<img src=".github/wikirung.svg" width="128" alt="WikiRung app icon">

# WikiRung for iOS

**The Wikipedia app, minimally modified to add the [OpenRung SDK](https://github.com/openrung/openrung-sdk).**

[![Build from source](https://img.shields.io/badge/Build-from%20source-1D8A4F?logo=apple&logoColor=white)](#get-it)
[![OpenRung SDK 0.3.3](https://img.shields.io/badge/OpenRung%20SDK-0.3.3-1D8A4F)](https://github.com/openrung/openrung-sdk)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE.txt)

[WikiRung for Android](https://github.com/openrung/wikirung-android) · [TeleRung for Android](https://github.com/openrung/telerung-android) · [TeleRung for iOS](https://github.com/openrung/telerung-ios)

</div>

---

WikiRung is a minimally modified Wikipedia client whose only addition is the
OpenRung SDK. It shows how the SDK fits into a large `URLSession` app: Wikipedia
loads directly while it can, and when the direct connection fails, the SDK
carries it through an OpenRung relay. No VPN, no network extension, no entitlement.

```mermaid
flowchart LR
    app["WikiRung"] -- "direct" --> wiki["Wikipedia"]
    app -. "if direct fails" .-> relay["OpenRung relay"] -.-> wiki
```

## The integration

The SDK starts once for Wikipedia's hosts, and the app's session configurations
pick it up:

```swift
try OpenRung.start(OpenRungConfig(hosts: ["wikipedia.org", "*.wikipedia.org",
                                          "wikimedia.org", "*.wikimedia.org"],
                                  telemetry: false))
configuration.openRung()   // on each URLSessionConfiguration the app makes
```

| File | Change |
| --- | --- |
| [`OpenRungPoc.swift`](Wikipedia/Code/OpenRungPoc.swift) | Starts the SDK and applies `openRung()` to the app's sessions, the article web view's included. |
| [`AppDelegate.swift`](Wikipedia/Code/AppDelegate.swift), [`Session.swift`](Wikipedia/Code/Session.swift) | Start it before the first session is made, and two hooks for the shared framework's session. |
| [`OpenRungSDK/`](OpenRungSDK) | The SDK's Swift package, with its Go core, linked as a local package. |

Everything else is what an unofficial fork needs: its own name, icon and bundle
identifier (`org.openrung.wikirung`), no usage reports and no Year in Review
campaign. [Full list of changes](OPENRUNG.md).

## Get it

There is no published iOS build. Build it yourself with Xcode: run
`./scripts/setup_bundle_id` once, then open `Wikipedia.xcodeproj` and run the
`Wikipedia` scheme, or:

```sh
xcodebuild -project Wikipedia.xcodeproj -scheme Wikipedia \
    -destination 'generic/platform=iOS Simulator' build
```

On Android, [download the APK](https://github.com/openrung/wikirung-android/releases/latest).

> [!NOTE]
> WikiRung is not made, endorsed or supported by the Wikimedia Foundation.
> Wikipedia is a trademark of the Wikimedia Foundation. Read
> [what the SDK sends](https://github.com/openrung/openrung-sdk#what-the-sdk-sends)
> before you use it.

## License

MIT, like the [Wikipedia app](https://github.com/wikimedia/wikipedia-ios) it is
based on. The OpenRung SDK is MPL-2.0 and carries its own
[third-party notices](OpenRungSDK/THIRD_PARTY_NOTICES.md).
