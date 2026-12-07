"""Renders the arcade-style sound effects used by the game into ./sounds/*.wav

The original arcade board played 4-bit wavetable voices. These are approximations
made from scratch with that same idea: a short 32-step 4-bit wave, swept in pitch.
Run:  python3 tools/generate_sounds.py
"""
import os
import wave
import numpy as np

SR = 22050
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sounds')
os.makedirs(OUT, exist_ok=True)

# 32-step wavetable, quantised to 16 levels (4 bit) like the arcade sound chip.
_x = np.arange(32) / 32.0
_raw = 0.62 * np.sin(2 * np.pi * _x) + 0.28 * np.sin(2 * np.pi * 2 * _x + 0.6) + 0.18 * np.sin(2 * np.pi * 3 * _x + 1.3)
_raw = (_raw - _raw.min()) / (_raw.max() - _raw.min())
TABLE = (np.round(_raw * 15) / 7.5) - 1.0


def sweep(f0, f1, dur, vol=1.0):
    n = int(SR * dur)
    t = np.arange(n) / SR
    freq = f0 * (f1 / f0) ** (t / dur)
    phase = np.cumsum(freq) / SR
    idx = (phase * 32).astype(int) % 32
    sig = TABLE[idx]
    env = np.minimum(1.0, t / 0.003) * (1.0 - t / dur) ** 0.6
    return sig * env * vol


def silence(dur):
    return np.zeros(int(SR * dur))


def place(parts):
    """parts = [(start_seconds, samples)] -> one mixed buffer."""
    end = max(int(SR * s) + len(x) for s, x in parts)
    buf = np.zeros(end)
    for s, x in parts:
        i = int(SR * s)
        buf[i:i + len(x)] += x
    return buf


def save(name, samples, peak=0.8):
    samples = samples / max(1e-9, np.max(np.abs(samples))) * peak
    data = (samples * 32767).astype('<i2')
    with wave.open(os.path.join(OUT, name + '.wav'), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())
    print('wrote', name, round(len(samples) / SR, 2), 's')


# "waka" is two different sounds played in turn: one rising, one falling.
save('waka_1', sweep(200, 640, 0.09))
save('waka_2', sweep(640, 200, 0.09))

# Fruit: six fast warbles, high-low-high-low...
save('fruit', place([(i * 0.066, sweep(1500, 380, 0.07) if i % 2 == 0 else sweep(380, 1500, 0.07)) for i in range(6)]))

# Fruit appears
save('spawn', place([(0, sweep(1000, 1500, 0.07)), (0.08, sweep(1500, 2000, 0.09))]))

# Death: falling swoops that sink lower each time, then two pops.
parts = []
for i in range(11):
    f = 1050 * (0.83 ** i)
    parts.append((i * 0.118, sweep(f, f * 0.52, 0.118)))
parts.append((1.38, sweep(720, 180, 0.07)))
parts.append((1.48, sweep(520, 140, 0.07)))
save('death', place(parts))

# Level cleared
notes = [523, 659, 784, 1047]
save('win', place([(i * 0.12, sweep(n, n, 0.4 if i == 3 else 0.11)) for i, n in enumerate(notes)]))

# New game blip
save('start', sweep(330, 660, 0.08))

# Walking on an empty cell: soft low tick
save('step', sweep(120, 90, 0.045), peak=0.35)

# Wall bump: short low-passed noise thud
rng = np.random.default_rng(7)
n = int(SR * 0.08)
noise = rng.uniform(-1, 1, n)
k = 12
noise = np.convolve(noise, np.ones(k) / k, mode='same') * (1 - np.arange(n) / n)
save('bump', noise, peak=0.55)
