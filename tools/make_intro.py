"""Announcer v3: Michael's own reading -> stepped, raised, exaggerated pitch on a robot (saw-carrier channel
vocoder) voice, with some of his own voice (pitched up) underneath for clarity, over the Deck the Halls bed.
usage: make_intro3.py OUT.wav ROBOT_MIX DRY_MIX"""
import sys, numpy as np, librosa, soundfile as sf, scipy.signal as sg
SR = 44100
out_path, RMIX, DMIX = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
rng = np.random.default_rng(7)
SCALE = [0, 2, 4, 5, 7, 9, 11]
SHIFT, SPREAD, HOLD = 8, 1.5, 5            # raise ~8 semitones, exaggerate his ups and downs 1.5x, hold notes 5 frames

y, _ = librosa.load('/home/claude/vo/mine.wav', sr=SR)
y = sg.lfilter(*sg.butter(2, 80, 'high', fs=SR), y)
y = y[int(0.85 * SR):int(20.0 * SR)]
y /= np.abs(y).max()

def quant(semi):
    o, r = divmod(int(round(semi)), 12)
    return o * 12 + min(SCALE, key=lambda s: abs(s - r))

n_fft, hop = 2048, 256
f0, vflag, _ = librosa.pyin(y, fmin=60, fmax=400, sr=SR, frame_length=n_fft, hop_length=hop)
med = np.nanmedian(f0)
# fill unvoiced gaps with the last voiced pitch so the robot holds its note between syllables
filled = np.copy(f0); last = med
for i in range(len(filled)):
    if np.isnan(filled[i]): filled[i] = last
    else: last = filled[i]
semis = 12 * np.log2(filled / med) * SPREAD
st = np.array([quant(s) for s in semis], float)
for i in range(len(st)):
    if i % HOLD: st[i] = st[i - 1]
fr = med * 2 ** ((st + SHIFT) / 12)
t_fr = librosa.frames_to_time(np.arange(len(fr)), sr=SR, hop_length=hop)
tt = np.arange(len(y)) / SR
f_s = np.interp(tt, t_fr, fr)
saw = lambda ph: 2 * ((ph / (2 * np.pi)) % 1) - 1
car = 0.5 * saw(2 * np.pi * np.cumsum(f_s) / SR) + 0.5 * saw(2 * np.pi * np.cumsum(f_s * 1.007) / SR)
vo = np.interp(tt, t_fr, np.nan_to_num(vflag.astype(float), nan=0))
car = car * (0.3 + 0.7 * vo) + rng.normal(0, 0.45, len(y)) * (1 - vo)
S = librosa.stft(y, n_fft=n_fft, hop_length=hop); C = librosa.stft(car, n_fft=n_fft, hop_length=hop)
def env(M, lift=60):
    lg = np.log(np.abs(M) + 1e-6); cep = np.fft.irfft(lg, axis=0); cep[lift:-lift] = 0
    return np.exp(np.fft.rfft(cep, axis=0).real[:M.shape[0]])
z = librosa.istft(C / env(C) * env(S), hop_length=hop, length=len(y))
z = sg.lfilter(*sg.butter(2, [150, 8000], 'bandpass', fs=SR), z); z /= np.abs(z).max()
dry = librosa.effects.pitch_shift(y, sr=SR, n_steps=SHIFT - 2)
dry = sg.lfilter(*sg.butter(2, [200, 8000], 'bandpass', fs=SR), dry); dry /= np.abs(dry).max()
voice = RMIX * z + DMIX * dry
voice /= np.abs(voice).max()

intro, tail = 2.6, 3.5
n = int((intro + len(voice) / SR + tail) * SR)
bed, _ = librosa.load('/home/claude/audio/deck_the_halls_mannheim_44.wav', sr=SR, offset=15.36, duration=n / SR)
bed = np.pad(bed, (0, max(0, n - len(bed))))[:n]; bed /= np.abs(bed).max()
start = int(intro * SR); end_v = start + len(voice)
duck = np.ones(n); duck[start - int(0.3 * SR):end_v] = 0.09
duck = np.convolve(duck, np.ones(int(0.3 * SR)) / int(0.3 * SR), mode='same')
fade = np.ones(n); fl = int(2.5 * SR); fade[-fl:] = np.linspace(1, 0, fl); fi = int(0.4 * SR); fade[:fi] = np.linspace(0, 1, fi)
out = bed * duck * fade * 0.75
voice = np.tanh(2.2 * voice) / np.tanh(2.2)        # gentle compression so the words stay loud
out[start:end_v] += 1.0 * voice
out /= np.abs(out).max() / 0.89
sf.write(out_path, out, SR)
print(out_path, round(n / SR, 1), 's')
