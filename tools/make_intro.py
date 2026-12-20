"""Announcer v2: higher, more sing-song robot voice (stepped melody on a saw carrier, mixed with the plain voice
pitched up for clarity), over a ducked bed taken from Michael's own Deck the Halls track."""
import numpy as np, librosa, soundfile as sf, scipy.signal as sg
SR = 44100
rng = np.random.default_rng(7)
SCALE = [0, 2, 4, 5, 7, 9, 11]

def load(i):
    y, _ = librosa.load(f'/home/claude/vo_{i}.wav', sr=SR)
    y, _ = librosa.effects.trim(y, top_db=35)
    y = librosa.effects.time_stretch(y, rate=0.88)              # a bit slower, more deliberate
    return y / (np.abs(y).max() + 1e-9)

def quant(semi):
    o, r = divmod(int(round(semi)), 12)
    return o * 12 + min(SCALE, key=lambda s: abs(s - r))

def robot(y, base, spread, rise=False):
    n_fft, hop = 2048, 256
    f0, vflag, _ = librosa.pyin(y, fmin=70, fmax=400, sr=SR, frame_length=n_fft, hop_length=hop)
    med = np.nanmedian(f0) if np.any(~np.isnan(f0)) else 120
    semis = 12 * np.log2(np.where(np.isnan(f0), med, f0) / med) * spread
    st = np.array([quant(s) for s in semis], float)
    hold = 5
    for i in range(len(st)):
        if i % hold:
            st[i] = st[i - 1]
    if rise:
        k = len(st); a = int(k * 0.45)
        st[a:] += np.repeat(np.arange(0, 12, 4), int(np.ceil((k - a) / 3)))[:k - a]      # three steps up
    fr = base * 2 ** (st / 12)
    t_fr = librosa.frames_to_time(np.arange(len(fr)), sr=SR, hop_length=hop)
    tt = np.arange(len(y)) / SR
    f_s = np.interp(tt, t_fr, fr)
    saw = lambda ph: 2 * ((ph / (2 * np.pi)) % 1) - 1
    car = 0.5 * saw(2 * np.pi * np.cumsum(f_s) / SR) + 0.5 * saw(2 * np.pi * np.cumsum(f_s * 1.007) / SR)
    vo = np.interp(tt, t_fr, np.nan_to_num(vflag.astype(float), nan=0))
    car = car * (0.3 + 0.7 * vo) + rng.normal(0, 0.4, len(y)) * (1 - vo)
    S = librosa.stft(y, n_fft=n_fft, hop_length=hop); C = librosa.stft(car, n_fft=n_fft, hop_length=hop)
    def env(M, lift=60):
        lg = np.log(np.abs(M) + 1e-6); cep = np.fft.irfft(lg, axis=0); cep[lift:-lift] = 0
        return np.exp(np.fft.rfft(cep, axis=0).real[:M.shape[0]])
    z = librosa.istft(C / env(C) * env(S), hop_length=hop, length=len(y))
    z = sg.lfilter(*sg.butter(2, [150, 8000], 'bandpass', fs=SR), z)
    z /= np.abs(z).max() + 1e-9
    dry = librosa.effects.pitch_shift(y, sr=SR, n_steps=5)          # plain voice, pitched up: keeps the words clear
    dry = sg.lfilter(*sg.butter(2, [250, 7000], 'bandpass', fs=SR), dry); dry /= np.abs(dry).max() + 1e-9
    out = 0.6 * z + 0.55 * dry
    return out / np.abs(out).max()

lines = [(0, 190, 1.3), (1, 200, 1.3), (2, 190, 1.4), (3, 205, 1.3), (4, 195, 1.3), (5, 205, 1.4), (6, 195, 1.3), (7, 210, 1.2)]
gaps = [0.35, 0.5, 0.2, 0.15, 0.6, 0.35, 0.8, 0.0]
voice = np.concatenate([np.concatenate([robot(load(i), b, s, rise=(i == 7)), np.zeros(int(g * SR))])
                        for (i, b, s), g in zip(lines, gaps)])

# music bed: Michael's Deck the Halls from the bass entry (15.36 s into the track)
intro, tail = 2.6, 3.5
n = int((intro + len(voice) / SR + tail) * SR)
bed, _ = librosa.load('/home/claude/audio/deck_the_halls_mannheim_44.wav', sr=SR, offset=15.36, duration=n / SR)
bed = np.pad(bed, (0, max(0, n - len(bed))))[:n]
bed /= np.abs(bed).max() + 1e-9
start = int(intro * SR); end_v = start + len(voice)
duck = np.ones(n); duck[start - int(0.3 * SR):end_v] = 0.2
duck = np.convolve(duck, np.ones(int(0.3 * SR)) / int(0.3 * SR), mode='same')
fade = np.ones(n); fl = int(2.5 * SR); fade[-fl:] = np.linspace(1, 0, fl)
fi = int(0.4 * SR); fade[:fi] = np.linspace(0, 1, fi)
out = bed * duck * fade * 0.75
out[start:end_v] += 0.9 * voice
out /= np.abs(out).max() / 0.89
sf.write('/home/claude/vo/Front Yard Light Show intro.wav', out, SR)
print('seconds', round(n / SR, 1))
