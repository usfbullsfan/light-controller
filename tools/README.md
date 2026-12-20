# Analysis and preview tools (working scripts)

These are the scripts used to build the shows. They were written in a Claude session with hard-coded paths
(`/home/claude/audio`, `/home/claude/stems`, ...); adjust paths before reuse. Audio is never committed.

Pipeline for a new song:
1. Convert the song to WAV (`ffmpeg -i song.m4a -ac 1 -ar 22050 audio/<song>.wav`, plus a 44.1 kHz copy for stems).
2. Split instruments: `python3 -m demucs -n htdemucs_6s -d cpu audio/<song>_44.wav -o stems` (piano/guitar/drums/bass/other/vocals).
3. `seg2.py`: beats, tempo, per-beat stem energy, novelty. `seg3.py`: structural events (band stops/returns, loudness steps).
   `seg4.py`: phrase splits counted from each section start. `tag.py`/`tagplot.py`: instrument tagging (AST model).
4. `refine2.py`: snap each cue to the exact band entry/dropout from the stems (25 ms). Cues are MUSIC TIME (from first note).
5. `render_v3.py <show>`: preview MP4 (LED simulation + now/next captions) with the song audio. `build_v3.py`: GIF exports.

Lessons: tracker tempo can be half-time (Nutrocker read 92, real 184.6); drum lead-ins precede the real band entry;
never split sections on an arbitrary bar grid; Michael's ear on the preview is the final check.
