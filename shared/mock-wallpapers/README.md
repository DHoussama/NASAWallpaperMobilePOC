# Offline wallpapers

Four original procedural illustrations—not NASA photos or real APOD records.
`LocalWallpaperCatalog` replaces API fetching; no network or API key is needed.

- Dates select repeatable artwork; ranges are inclusive and newest-first.
- Android copies assets to internal files; iOS reads bundled files via `UIImage`.
- Bookmarks retain SQLite storage; existing bookmarks may still reference remote URLs.
- `tools/generate_mock_wallpapers.py` reproduces the committed PNGs using Python's
	standard library. Generation is not required at build/runtime.

The live API code remains available but is not used for wallpaper fetching.