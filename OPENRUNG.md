# WikiRung for iOS

**WikiRung** is the [Wikipedia iOS app](https://github.com/wikimedia/wikipedia-ios)
with the [OpenRung SDK](https://github.com/openrung/openrung-sdk) added, to
show how the SDK fits into a large `URLSession` app. It reads Wikipedia
directly while it can; when the direct connection fails, the SDK carries it
through an OpenRung relay. No VPN, no network extension, no entitlement.

> [!NOTE]
> WikiRung is not made, endorsed or supported by the Wikimedia Foundation.
> Wikipedia is a trademark of the Wikimedia Foundation. There is no published
> build: build it yourself, and read the SDK's
> [privacy notes](https://github.com/openrung/openrung-sdk#what-the-sdk-sends).
> WikiRung for Android has an [APK](https://github.com/openrung/wikirung-android/releases/latest).

## What was changed

| File | Change |
| --- | --- |
| [`OpenRungPoc.swift`](Wikipedia/Code/OpenRungPoc.swift) | Starts the SDK for `wikipedia.org`, `wikimedia.org` and their subdomains, applies `openRung()` to the app's session configurations, and reports TLS failures. |
| [`AppDelegate.swift`](Wikipedia/Code/AppDelegate.swift) | Starts it before the first session is made. |
| [`Session.swift`](Wikipedia/Code/Session.swift) | Two hooks, so the shared framework's session (the article web view included) goes through the SDK. |
| [`EventPlatformClient.swift`](WMF%20Framework/Event%20Platform/EventPlatformClient.swift) | Usage reports are not sent from this fork. |
| [`OpenRungSDK/`](OpenRungSDK) | The SDK's Swift package, 0.3.3, with its Go core, linked as a local package. |
| [`scripts/wikirung_brand.py`](scripts/wikirung_brand.py) | Draws the WikiRung icons, wordmark and artwork in place of the Wikipedia marks. |
| `Wikipedia-Info.plist`, the `InfoPlist.strings` translations, `project.pbxproj`, [`WikipediaAppUtils.m`](Wikipedia/Code/WikipediaAppUtils.m) | The name WikiRung in every language, the bundle identifier `org.openrung.wikirung` and a WikiRung user agent. |
| [`WMFYearInReviewDataController.swift`](WMFData/Sources/WMFData/Data%20Controllers/Year%20In%20Review/WMFYearInReviewDataController.swift) | Year in Review, the Wikimedia Foundation's campaign, is not offered. |

## Build

Run `./scripts/setup_bundle_id` once, then open `Wikipedia.xcodeproj` and run
the `Wikipedia` scheme, or:

```sh
xcodebuild -project Wikipedia.xcodeproj -scheme Wikipedia \
    -destination 'generic/platform=iOS Simulator' build
```

## License

MIT, like the Wikipedia app. The SDK is MPL-2.0 and carries the notices in
[`OpenRungSDK/THIRD_PARTY_NOTICES.md`](OpenRungSDK/THIRD_PARTY_NOTICES.md).
