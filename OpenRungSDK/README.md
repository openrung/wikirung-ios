# OpenRung SDK (vendored)

A copy of the Swift package from `openrung/openrung-sdk` at `main`, commit
`a0ce319` (SDK 0.3.3), with the Go core
(`ios/OpenRungCore.xcframework`) built by `sh scripts/build-ios.sh` from that
tree's `binding/` (`sdkcore` 0.3.0). Nothing here is edited. Licence:
MPL-2.0 (`LICENSE`); what the Go core links is in `THIRD_PARTY_NOTICES.md`.

To update: build the SDK, then copy `Package.swift`, `ios/Sources`,
`ios/Tests` and `ios/OpenRungCore.xcframework` over these.
