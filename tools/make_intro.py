"""Electrical-parade-style announcer: TTS lines -> robot channel vocoder (stepped, sing-song pitch on a saw carrier)
over an original bouncy synth backing (C - Am - F - G). Nothing here samples or quotes existing music."""
import numpy as np, librosa, soundfile as sf, scipy.signal as sg
SR = 44100
rng = np.random.default_rng(7)

def load(i):
    y, sr = librosa.load(f'/home/claude/vo_{i}.wav', sr=SR)
    y, _ = librosa.effects.trim(y, top_db=35)
    return y / (np.abs(y).max() + 1e-9)

# ---------------- robot vocoder
SCALE = [0, 2, 4, 5, 7, 9, 11]
def quant(semi):
    o, r = divmod(int(round(semi)), 12)
    best = min(SCALE, key=lambda s: abs(s - r))
    return o * 12 + best

def robot(y, base=130.0, spread=0.55, final_rise=False):
    n_fft, hop = 2048, 256
    f0, vflag, _ = librosa.pyin(y, fmin=70, fmax=400, sr=SR, frame_length=n_fft, hop_length=hop)
    f0 = np.where(np.isnan(f0), np.nan, f0)
    med = np.nanmedian(f0) if np.any(~np.isnan(f0)) else base
    semis = 12 * np.log2(np.where(np.isnan(f0), med, f0) / med) * spread
    # hold each note for >= 6 frames (stepped, robotic) and quantize to the major scale
    st = np.array([quant(s) for s in semis], float)
    for i in range(1, len(st)):
        if abs(st[i] - st[i - 1]) < 1.5 or (i % 6):
            st[i] = st[i - 1] if (i % 6) else st[i]
    if final_rise:                                   # the title climbs up in steps at the end
        k = len(st); st[int(k * 0.55):] += np.linspace(0, 7, k - int(k * 0.55)).round() // 2 * 2
    fr = base * 2 ** (st / 12)
    # carrier: two detuned saws + a little noise for consonants
    t_fr = librosa.frames_to_time(np.arange(len(fr)), sr=SR, hop_length=hop)
    tt = np.arange(len(y)) / SR
    f_s = np.interp(tt, t_fr, fr)
    ph1 = 2 * np.pi * np.cumsum(f_s) / SR; ph2 = 2 * np.pi * np.cumsum(f_s * 1.006) / SR
    saw = lambda ph: 2 * ((ph / (2 * np.pi)) % 1) - 1
    car = 0.5 * saw(ph1) + 0.5 * saw(ph2)
    vo = np.interp(tt, t_fr, np.nan_to_num(vflag.astype(float), nan=0))
    car = car * (0.35 + 0.65 * vo) + rng.normal(0, 0.35, len(y)) * (1 - vo)
    S = librosa.stft(y, n_fft=n_fft, hop_length=hop); C = librosa.stft(car, n_fft=n_fft, hop_length=hop)
    def env(M, lift=40):
        lg = np.log(np.abs(M) + 1e-6); cep = np.fft.irfft(lg, axis=0)
        cep[lift:-lift] = 0
        return np.exp(np.fft.rfft(cep, axis=0).real[:M.shape[0]])
    out = C / env(C) * env(S)
    z = librosa.istft(out, hop_length=hop, length=len(y))
    z = sg.lfilter(*sg.butter(2, [120, 7000], 'bandpass', fs=SR), z)
    z = z / (np.abs(z).max() + 1e-9)
    dry = sg.lfilter(*sg.butter(2, [300, 6000], 'bandpass', fs=SR), y)      # a little of the plain voice for clarity
    z = 0.75 * z + 0.3 * dry / (np.abs(dry).max() + 1e-9)
    return z / (np.abs(z).max() + 1e-9)

# ---------------- original backing track
BPM = 128; BEAT = 60 / BPM; SX = BEAT / 4
def note(m): return 440 * 2 ** ((m - 69) / 12)
def env_ad(n, a=0.004, d=0.12):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)
def osc(freq, n, kind='saw'):
    ph = 2 * np.pi * freq * np.arange(n) / SR
    if kind == 'sq': return np.sign(np.sin(ph))
    if kind == 'tri': return 2 / np.pi * np.arcsin(np.sin(ph))
    return 2 * ((freq * np.arange(n) / SR) % 1) - 1

CHORDS = [(48, [60, 64, 67, 72]), (45, [57, 60, 64, 69]), (41, [53, 57, 60, 65]), (43, [55, 59, 62, 67])]
ARP = [0, 1, 2, 3, 2, 1, 0, 1, 2, 3, 2, 1, 2, 3, 2, 1]

def bars(nbars, start_bar=0):
    n = int(nbars * 16 * SX * SR) + SR
    mix = np.zeros(n)
    for b in range(nbars):
        root, ch = CHORDS[(start_bar + b) % 4]
        for s in range(16):
            i0 = int(((b * 16) + s) * SX * SR)
            # arpeggio: plucky saw, octave up
            L = int(SX * SR * 0.95)
            f = note(ch[ARP[s]] + 12)
            v = osc(f, L) * 0.5 + osc(f * 1.004, L) * 0.5
            mix[i0:i0 + L] += 0.18 * v * env_ad(L, d=0.07)
            if s % 2 == 0:                                   # bouncy octave bass on 8ths
                L2 = int(SX * SR * 1.6)
                fb = note(root + (12 if s % 4 else 0))
                mix[i0:i0 + L2] += 0.22 * osc(fb, L2, 'sq') * env_ad(L2, d=0.09)
            if s % 4 == 2:                                   # offbeat hat
                L3 = int(0.05 * SR)
                mix[i0:i0 + L3] += 0.06 * rng.normal(0, 1, L3) * env_ad(L3, d=0.012)
            if s % 8 == 0:                                   # soft kick
                L4 = int(0.18 * SR); tt = np.arange(L4) / SR
                mix[i0:i0 + L4] += 0.35 * np.sin(2 * np.pi * (50 + 90 * np.exp(-tt / 0.03)) * tt) * np.exp(-tt / 0.08)
    mix = sg.lfilter(*sg.butter(1, 9000, 'low', fs=SR), mix)
    return mix

def fanfare(n_sec=2.6):
    n = int(n_sec * SR); t = np.arange(n) / SR
    z = np.zeros(n)
    for m in (60, 64, 67, 72, 76, 79):
        z += (osc(note(m), n) * 0.5 + osc(note(m) * 1.005, n) * 0.5) * 0.12
    z *= np.minimum(1, t / 0.01) * np.exp(-t / 0.9)
    z += 0.05 * rng.normal(0, 1, n) * np.exp(-t / 0.5)        # cymbal-ish wash
    return z

lines = [(0, 125, 0.5), (1, 135, 0.5), (2, 130, 0.55), (3, 140, 0.55), (4, 130, 0.5), (5, 140, 0.55), (6, 135, 0.5), (7, 145, 0.6)]
gaps = [0.30, 0.45, 0.15, 0.10, 0.55, 0.30, 0.70, 0.0]
voice_parts = []
for (i, base, spread), g in zip(lines, gaps):
    v = robot(load(i), base=base, spread=spread, final_rise=(i == 7))
    voice_parts.append(np.concatenate([v, np.zeros(int(g * SR))]))
voice = np.concatenate(voice_parts)

intro = 2 * 16 * SX                                           # two bars of music before the voice
total_bars = int(np.ceil((intro + len(voice) / SR) / (16 * SX))) + 1
music = bars(total_bars)
start = int(intro * SR)
end_v = start + len(voice)
out = np.zeros(max(len(music), end_v + int(3.5 * SR)))
# duck the music under the voice
duck = np.ones(len(out)); duck[start - int(0.3 * SR):end_v] = 0.22
duck = np.convolve(duck, np.ones(int(0.25 * SR)) / int(0.25 * SR), mode='same')
m = music[:len(out)]; m = np.pad(m, (0, len(out) - len(m)))
cut = end_v + int(0.15 * SR)                                  # music stops for the fanfare
m[cut:] = 0
out += m * duck
out[start:end_v] += 0.85 * voice
fan = fanfare(); out[cut:cut + len(fan)] += fan[:len(out) - cut]
out = out[:cut + len(fan)]
out = out / np.abs(out).max() * 0.89
fade = int(0.02 * SR); out[:fade] *= np.linspace(0, 1, fade)
sf.write('/home/claude/vo/Front Yard Light Show intro.wav', out, SR)
print('seconds', round(len(out) / SR, 1), 'voice', round(len(voice) / SR, 1))
