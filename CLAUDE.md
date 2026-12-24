# Net light show controller: handoff notes

Context for a Claude Code session running on Michael's mini PC (`minipc-1`, Ubuntu; Home Assistant runs here in a KVM VM).

## Goal
Run three music-synced Christmas light shows on a **Govee H6811 net light** (40 x 12 grid = 480 LEDs) with no tapping:
the phone plays the song (Apple Music) in the front yard; this controller drives the net over the LAN.

## How sync works
1. Michael opens the remote page (`python3 -m netshow.server`, port 8765) on his phone over UniFi Teleport.
2. He pauses the song at 0:00 in Apple Music (downloaded tracks start with sound immediately), then taps a show.
3. The net counts down red, blue, yellow, green (1 s each, LAN), then goes BLANK = press play. t = 0 is the blank.
4. Cue times in `data/final_cues.json` are **music time = seconds from the first note** (not from file start).
   Offset (blank -> first note) defaults to the audible pre-roll only: `lead_in_s - silence_s` in
   data/analysis/beats.json (our analysis copies had digital silence in front that his downloads don't). "Keep this
   timing" saves offset+nudge to `data/timing.json` (local). The page has live ±nudge.

## Status (2026-12-20)
- Scenes, cues and timing were built and reviewed with Michael against preview videos (Nutrocker reviewed closely; Wizards
  = "Santa show", Mad Russian = "Christmas Eve show", both traditional Christmas imagery; no wizards/Russian themes).
- **Live streaming tested on the real net: NOT viable.** The razer stream only drives the first ~240 LEDs (left half,
  column-wise, up to col 19 / row ~8-12) regardless of colour count (20/40/80 all fill the same region); 240- and
  255-colour packets are ignored (255 also wedged LAN control); the 2nd header byte (`--hdr 1`) changed nothing.
- **Active plan: B (DIY scenes via cloud), implemented in `netshow/scene_player.py` + `netshow/cloud.py`.**
  Countdown uses documented LAN solid colours (red, blue, yellow, green, then blank = press play; t=0 at blank).
  Switches go out LEAD = 1.0 s early (each cloud call is a fresh HTTPS request: a shared keep-alive connection
  queued calls into 30-60 s delays); cues thinned to <=8 (some shows 9) per 60 s (`data/protected_cues.json`).
  Plan B is the server default (`--stream` = old LAN stream mode). Only one run at a time (RLock + per-run stop
  event; a replaced run must not stop the new run's keep-alive pings).
  Phone page = netshow/page.html (status bar, full show, one song, timing, update button). Server logs each tap.
- Needs: Govee API key in `data/govee_api_key` (gitignored; done on the mini PC). DIY scenes uploaded per show, one Govee
  group per song, each titled exactly with its upload name from `data/upload_names.json` (internal scene code -> title):
  Nutrocker = "N1".."N18", Santa show (Wizards) = "S1".."S14", Christmas Eve (Mad Russian) = "C1".."C11",
  Deck the Halls = "D1".."D15", Christmas Can-Can = "K1".."K15", numbered by first appearance; a scene already uploaded
  for another show is reused by its existing title (e.g. the Santa show plays N2/N6/N8/N9). Verified: the API returns only {name, value} per DIY scene, no group, so titles must be unique. Matching ignores case/spaces/leading zeros (N1 == N01).
  H6811 advertises DIY scenes as type devices.capabilities.dynamic_scene / instance diyScene; set_diy uses what's advertised. `python3 -m netshow.cloud check` reports what's missing.
- Verified 2026-12-20: API lists the H6811's DIY scenes and switches them (code 200). Round trip from Michael's Mac
  sandbox 630-920 ms; measure from the mini PC before tuning LEAD.
- Confirmed by Michael on the real net: Govee plays uploaded GIFs at their own frame timing.

## Full show (added 2026-12-20)
Phone page "Play full show": the browser plays `data/intro.m4a` (announcer; local only, never committed: the repo is
public and the bed is from a commercial track), the net shows the opening pageant (DIY scene "I1"), then one countdown;
Michael presses play on his Apple Music playlist's first song on the blank and the playlist plays straight through;
every next song's show starts at previous start + (`duration_s` - `silence_s`) + `gap_s` (default 0). Order + gap: `data/fullshow.json` (saved from the page; default
`data/fullshow.default.json`). Cues are re-thinned across song boundaries (<=9/min, each song's first cue kept).

## Step 1 (do this first): probe the real device
`python3 -m netshow.probe` (LAN Control must be ON for the net in the Govee app; this host must be on the same L2/VLAN,
UDP 4001/4002/4003; multicast 239.255.255.250 must not be blocked by UniFi).
It walks Michael through what he sees and writes `data/layout.json`. Unknowns it answers:
- Does the H6811 accept the undocumented DreamView/"razer" stream at all? (packet format in `netshow/govee_lan.py`)
- How many colour slots it renders (count byte is 8-bit, so max 255 per packet; the net has 480 LEDs).
  If < 480, `sender.py` downsamples the 40x12 frame into blocks. Maybe the 2nd header byte is a high size byte (`size16`).
- Slot order on the grid. Set `"order"` in layout.json by hand from the probe note (options in `sender.py`).
- Max frame rate (player defaults to 20 fps).

## If streaming is NOT supported: plan B
Switch uploaded DIY scenes on cue instead of streaming:
- The GIFs (one per scene code) were delivered separately; Michael uploads each as a DIY scene named with its code (N06, X12…).
- Switch via Govee cloud API v2 (needs a Govee API key): list DIY scenes, then `devices.capabilities.diy_scene` control.
  **Limit: 10 control requests per minute per device**; the densest minute has ~10 cues, so thin cues to <=8/min.
  Cloud latency ~200-400 ms: send each switch ~0.3 s early. Verify the exact v2 endpoint/payload against Govee docs.
- Or govee2mqtt in HA (DIY scenes need the API key too).
- The countdown uses LAN solid colours instead (no DIY scene needed).

## Later (nice to have)
- Hubspace smart plugs (path lights/arch/trees, inflatables, left Star Shower) via the community HACS integration, for
  section-level moments only (cloud lag ~seconds, don't cycle inflatables). The outlet feeding the net must stay on.
- HA button/script to start a show instead of the web page.

## Design rules learned on the real net (keep these)
- Black background. Dim colours render bright (a 30,0,30 background showed as lavender). Use full-brightness colours only.
- Features >= 2 px; 1-px dark gaps smear away. Lit details on black survive better than dark details on lit areas.
- Few, bold objects per scene. The net sags in the middle.
- Any writing uses the skinny font (show/thin.py). A lot of detail is lost on the real net. (Learned at the first full show,
  2026-12-23; don't retro-change shipped shows, recordings already exist.)

## Files
- `show/` scene generators (each scene = 10 frames of 40x12 RGB), `show/shows.py` = scene catalog + `BEAT` per show.
- `data/final_cues.json` = [music_time, scene_code] per show. `netshow/` = LAN protocol, probe, player, sender, phone server.
- Dry run without hardware: `python3 -m netshow.server --dry-run`.

## Workflow
Changes are designed in a Claude chat with Michael (previews reviewed there), committed and pushed to
`usfbullsfan/light-controller`, then pulled on the mini PC. `tools/` holds the analysis/preview scripts;
`data/analysis/beats.json` holds the beat grids (file time; subtract lead_in_s for music time).

## Local (untracked) files on the mini PC
`data/device.json` (remembered net IP, set by any tool's `--ip`; shipped default `data/device.default.json` = 10.5.10.168),
`data/layout.json` (probe results), `data/timing.json` (saved timing), `data/fullshow.json` (song order),
`data/intro.m4a` (announcer). `./update` never touches these.
The net (10.5.10.168) is on a different VLAN from the mini PC: multicast discovery won't work, direct UDP does.

## Network quirk (found on the real setup)
After a few LAN commands the net stops responding to UDP from the mini PC (the Govee app still works via cloud) until it
is pinged. Cause: cross-VLAN path via the UniFi gateway going stale (ARP aging and/or the device's Wi-Fi power-save).
`Govee.wake()` pings before streaming and `Govee.keepalive()` pings every 2 s while streaming (used by paint, probe, sender).
