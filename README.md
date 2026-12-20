# netshow-controller

Music-synced Christmas shows for a Govee H6811 net light, streamed live over the LAN from a mini PC.

```
pip install -r requirements.txt          # pillow
python3 -m netshow.probe                 # once: tests the net, writes data/layout.json
python3 -m netshow.server                # phone remote on http://<this-pc>:8765
```

Update to the latest version any time with `./update` (pulls from GitHub, refreshes packages).

On the phone (over Teleport): cue the song in Apple Music, pause, tap a show, press play on the green ▶ after the 5-4-3-2-1 countdown.
Use the ± buttons if the lights run ahead of or behind the music, then "Keep this timing".

See CLAUDE.md for the full context, unknowns and plan B.
