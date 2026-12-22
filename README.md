<p align="center"><img src="assets/icon.png" width="128" alt="Globe Ghost icon"></p>

# Globe Ghost

**[⬇ Download Ghost.exe](https://github.com/danielzhang122/globe-ghost/releases/latest)** (Windows)

Windows Tkinter front end for [pymobiledevice3](https://github.com/doronz88/pymobiledevice3) (`developer dvt simulate-location`) to simulate iOS GPS locations over USB or Wi-Fi.

## Features

- **Set / clear location** by coordinates, OSM Nominatim address search, presets (incl. edge cases), or saved bookmarks (`%APPDATA%\Spoofer\bookmarks.json`)
- **Live map** (cached in `%LOCALAPPDATA%\Spoofer\tiles`): click to pick coords, right-click to set location / add waypoints / place geofence, live position and trail
- **Roaming**: multi-waypoint routes along real roads (OSRM), footpaths/trails (Valhalla), or straight lines; optional looping, live speed/mode/waypoint edits without dropping the session, auto-resume on reconnect
- **Wander**: random walk within a radius for a set duration
- **Scenarios**: scriptable repeatable runs (`start`, `wait`, `walk/run/cycle/drive to`, `wander`, `roads on/off`, `clear`) with map preview
- **Geofence tester**: repeated multi-speed/heading passes across a circular region with timestamped `ENTER` / `EXIT` logs
- **USB & Wi-Fi** with auto-reconnect, plus helpers for iOS 17+ `tunneld`, device listing, and Developer Disk Image auto-mount

## Requirements

- Windows + Python 3.10+ (still required for `Ghost.exe`, which shells out to `pymobiledevice3`)
- `pip install pymobiledevice3` (plus `tkintermapview` when running from source)
- **Apple Devices** (Microsoft Store) or iTunes for USB drivers
- iPhone trusted on the PC with **Developer Mode** enabled (`python -m pymobiledevice3 amfi reveal-developer-mode`, then Settings → Privacy & Security)

## Usage

Run `Ghost.exe` or `python gps_injector.py`:

1. **iOS 17+:** click **Start tunnel (admin)** (or run `python -m pymobiledevice3 remote tunneld` elevated). Don't click inside the tunnel console (Windows QuickEdit pauses it). For iOS 16 and older, untick **iOS 17+**.
2. Unlock the phone and click **Auto-mount DDI** (required once per phone reboot).
3. Set a location, start a route/scenario, or click **Clear location** to restore real GPS. (Phone can lock once the location is set.)

**Wi-Fi notes:** both devices must be on the same network with Windows network profile set to **Private** (no client isolation). Connect over USB once (~10 s) so the device registers for network discovery (`ConnectionType: Network`).

## Scenarios

One command per line (`#` comments). Targets take `"address"`, `@Bookmark`, or `lat, lon`:

```text
start "Times Square, New York"
wait 30s                              # 30s, 2m, 1h30m ...
walk to "Bryant Park, New York"       # walk / run / cycle / drive to <place>
wander 150m for 5m
drive to @Office at 30 km/h
roads off                             # straight lines (roads on to undo)
clear                                 # must be last
```

Use **Check & preview** to validate and plot without touching the phone; save/load as `.txt`.

## Geofence testing

Right-click the map to place a geofence centre, then set radius, speeds, dwell time, and pass count. Each pass crosses at a new heading and logs `ENTER geofence` / `EXIT geofence` timestamps to compare against your app's region events. Leave enough start distance and dwell time for iOS region-monitoring latency.

## Building

```powershell
pip install pyinstaller
pyinstaller Ghost.spec   # -> dist\Ghost.exe
```

## Layout

`gps_injector.py` is the entry point; everything else lives in `spoofer/`:

| Module | Role |
|---|---|
| `geo.py` | Distance, resampling, bearing math |
| `net.py` | HTTP, Nominatim search, tile cache |
| `routing.py` | OSRM (roads) and Valhalla (footpaths) routing |
| `tracks.py` | 1 Hz track generation (roam, wander, geofence) |
| `scenario.py` | Scenario parser and compiler |
| `device.py` | `pymobiledevice3` wrapper and DVT session lifecycle |
| `bookmarks.py` | Bookmark persistence |
| `ui/` | Tkinter window (`app.py`, area mixins, shared `widgets`) |

## Troubleshooting

| Error | Cause / fix |
|---|---|
| `Failed to connect to usbmuxd socket` | Install Apple Devices or iTunes |
| `Unable to connect to tunneld` | Start `tunneld`; if open, press Esc in its console (QuickEdit) |
| `Device is password protected` / `DeviceLocked` | Unlock phone and retry |
| `Failed to start service` | Enable Developer Mode and run Auto-mount DDI |
| `Device is not connected` | Check List devices / Check tunnel and Wi-Fi notes |

## Credits

- [pymobiledevice3](https://github.com/doronz88/pymobiledevice3) (GPL-3.0): iOS communication & `tunneld`
- [OpenStreetMap](https://www.openstreetmap.org/copyright) ([ODbL](https://opendatacommons.org/licenses/odbl/)) & [Nominatim](https://nominatim.org/): tiles and geocoding (1 req/s throttled, tiles cached)
- [FOSSGIS](https://www.fossgis.de/): public [OSRM](https://github.com/Project-OSRM/osrm-backend) and [Valhalla](https://github.com/valhalla/valhalla) routing instances
- [TkinterMapView](https://github.com/TomSchimansky/TkinterMapView) (CC0), [PyInstaller](https://pyinstaller.org/)
