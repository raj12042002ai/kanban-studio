# Scripts

Start and stop the app in Docker. Container and image are both named `pm`; port 8000; SQLite data in the `pm-data` volume; env from the root `.env`.

- `start.sh` / `stop.sh` - Mac and Linux
- `start.ps1` / `stop.ps1` - Windows (PowerShell)

Start rebuilds the image and replaces any running `pm` container.
