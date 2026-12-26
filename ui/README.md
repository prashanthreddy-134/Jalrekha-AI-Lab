# Jalrekha AI Lab — Browser UI preview

Open `index.html` in a modern browser. Keep the `fonts/` directory next to it so the local Denora and Vellane font files can load.

## Font placement
- **Denora**: main hero headline.
- **Vellane**: section and panel headings.
- **DM Sans / Manrope**: interface text, labels, metrics, and controls (loaded from Google Fonts when online).

## Important implementation note
This is a standalone front-end demonstration. Its generator uses a small illustrative in-page corpus; it does **not** call the Python n-gram implementation in `../tinygen/` or read the actual training dataset. The Python model, tests, experiments, metrics, and results remain in the project root and are run separately using the commands in the main README.

The supplied Denora and Vellane font packages state personal-use-only / no-commercial-use terms. See the included license notices and obtain the appropriate commercial licenses before commercial or corporate deployment.
