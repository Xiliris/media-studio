# Plan: automated in-game recording for FiveM (future)

Goal: Claude asks for a shot ("police car chase at night through Vinewood, 6 s, low tracking camera") and gets clean,
HUD-free gameplay footage in `media/<brand>/<name>/`, ready for `ingest.py` and the templates. Today footage is imported by hand
(`ingest.py`); this plan adds a capture loop. Build it on the D11 TEST server, never on the live Godzilla server.

## Pieces

1. **`d11_cinecam` resource (client Lua + NUI-free)** on the test server
   - Server-side command/HTTP endpoint (txAdmin-safe, ACE `cinecam.use`) receives a shot JSON:
     `{ "map_pos": [x,y,z], "time": "23:00", "weather": "CLEAR", "camera": {"type":"track|orbit|dolly|static", "path":[...], "fov":40, "duration":6},
        "actors": [{"model":"police3","driver":"s_m_y_cop_01","task":"chase","target":1}], "hide_hud": true }`
   - Sets time/weather, spawns actors with tasks (TaskVehicleChase, TaskVehicleDriveToCoord), drives a scripted camera
     (`CreateCam`, `SetCamParams` interpolation, `ShakeCam` for handheld), hides HUD/radar/notifications/chat
     (`DisplayHud(false)`, `DisplayRadar(false)`, our own UI resources told to hide via an event).
   - Emits `cinecam:started` / `cinecam:finished` with exact timestamps.
2. **Recorder on the capture PC**: OBS Studio with obs-websocket v5 (built in). A small Python client
   (`tools/capture.py`) connects to OBS, starts recording on `cinecam:started` (received through a local websocket bridge in
   the resource or by polling the server endpoint), stops on `finished`, renames the file to the shot id.
   Settings: NVENC HEVC CQ 16, 60 fps CFR, 1440p or 4K canvas, game audio on a separate track (radio muted by the shot).
3. **Shot list → batch**: `tools/capture.py shots.json` runs shots one after another with a reset between them, then calls
   `ingest.py` on the results so QC sheets and highlights are ready.
4. **Rockstar Editor alternative** for cinematic quality: record with `StartRecording(1)` / `StopRecordingAndSaveClip()`
   from the resource, then export from the editor by hand (no automation API). Use for hero shots only.

## Safety and consent

- Test server only, whitelisted to staff; no real players in frame unless they agree (faces/names of others need consent).
- Blur player names, IDs, IPs and staff panels (`ffmpeg-skill redact.py`) if any slip through.
- In-game radio and any licensed audio muted during capture.

## Steps when we build it

1. Write `d11_cinecam` against `d11_core` conventions (not on Godzilla production).
2. Add obs-websocket client `tools/capture.py` (Python `obsws-python`, MIT) with a dry-run mode.
3. Ten reference shots (car chase, city flyover, interior dolly, character close-up, sunset orbit) as `media/shots/*.json`.
4. Measure: drift between `started` and the first recorded frame (sync), dropped frames, GPU load during capture.
5. Wire into the master skill: "need gameplay of X" → capture → ingest → template slot.
