#!/usr/bin/env python3
"""Synthesize an original, royalty-free upbeat indie-game track (~21s)."""
import numpy as np, wave, struct

SR = 44100
BPM = 122
beat = 60.0 / BPM
DUR = 21.0
N = int(DUR * SR)
t = np.arange(N) / SR
mix = np.zeros(N)

def env(length, a=0.005, d=0.08, s=0.0, r=0.05, sus_level=0.0):
    n = int(length * SR)
    e = np.zeros(n)
    ai = max(1, int(a * SR)); di = max(1, int(d * SR)); ri = max(1, int(r * SR))
    e[:ai] = np.linspace(0, 1, ai)
    de = np.linspace(1, sus_level, di)
    e[ai:ai+di] = de[:max(0, n-ai)][:di]
    if ai+di < n:
        e[ai+di:] = sus_level
    ren = min(ri, n)
    e[-ren:] *= np.linspace(1, 0, ren)
    return e

def add(freq, start, length, amp, kind="pluck", detune=0.0):
    s0 = int(start * SR)
    n = int(length * SR)
    if s0 + n > N:
        n = N - s0
    if n <= 0:
        return
    tt = np.arange(n) / SR
    if kind == "pluck":
        wave_ = (np.sin(2*np.pi*freq*tt)
                 + 0.5*np.sin(2*np.pi*2*freq*tt)
                 + 0.25*np.sin(2*np.pi*3*freq*tt))
        e = env(length, a=0.003, d=length*0.9, r=0.02)[:n]
    elif kind == "bass":
        wave_ = (np.sin(2*np.pi*freq*tt)
                 + 0.35*np.sin(2*np.pi*2*freq*tt)
                 + 0.12*np.sin(2*np.pi*3*freq*tt))
        e = env(length, a=0.008, d=0.05, r=0.06, sus_level=0.75)[:n]
    elif kind == "pad":
        wave_ = (np.sin(2*np.pi*freq*tt)
                 + np.sin(2*np.pi*freq*(1+0.004)*tt)
                 + 0.6*np.sin(2*np.pi*2*freq*tt))
        e = env(length, a=0.15, d=0.2, r=0.3, sus_level=0.8)[:n]
    else:
        wave_ = np.sin(2*np.pi*freq*tt)
        e = env(length)[:n]
    mix[s0:s0+n] += amp * wave_ * e

def kick(start, amp=0.9):
    s0 = int(start * SR); n = int(0.18 * SR)
    if s0+n > N: n = N-s0
    if n<=0: return
    tt = np.arange(n)/SR
    f = 120*np.exp(-tt*32) + 45
    body = np.sin(2*np.pi*np.cumsum(f)/SR)
    e = np.exp(-tt*18)
    mix[s0:s0+n] += amp*body*e

def hat(start, amp=0.22, length=0.04):
    s0 = int(start*SR); n=int(length*SR)
    if s0+n>N: n=N-s0
    if n<=0: return
    noise = np.random.RandomState(s0).randn(n)
    e = np.exp(-np.arange(n)/SR*90)
    mix[s0:s0+n] += amp*noise*e

def clap(start, amp=0.4):
    s0=int(start*SR); n=int(0.12*SR)
    if s0+n>N: n=N-s0
    if n<=0: return
    noise=np.random.RandomState(s0+7).randn(n)
    e=np.exp(-np.arange(n)/SR*30)
    mix[s0:s0+n]+=amp*noise*e

# Note freqs
NOTE = {"C3":130.81,"D3":146.83,"E3":164.81,"F3":174.61,"G3":196.00,"A3":220.00,"B3":246.94,
        "C4":261.63,"D4":293.66,"E4":329.63,"F4":349.23,"G4":392.00,"A4":440.00,"B4":493.88,
        "C5":523.25,"D5":587.33,"E5":659.25,"G5":783.99}
BASS = {"C2":65.41,"G2":98.00,"A2":110.00,"F2":87.31}

# Progression I-V-vi-IV in C, one chord per bar (4 beats)
prog = [
    ("C2", ["C4","E4","G4","C5"]),
    ("G2", ["G3","B3","D4","G4"]),
    ("A2", ["A3","C4","E4","A4"]),
    ("F2", ["F3","A3","C4","F4"]),
]

bar = beat*4
nbars = int(DUR/bar)+1
sixteenth = beat/4

for b in range(nbars):
    chord = prog[b % len(prog)]
    bar_start = b*bar
    if bar_start >= DUR: break
    root, arp = chord
    # bass: root on each beat
    for k in range(4):
        add(BASS[root], bar_start+k*beat, beat*0.95, 0.5, "bass")
    # pad chord sustained (quieter, warmth)
    for note in arp[:3]:
        add(NOTE[note]/2, bar_start, bar*0.98, 0.06, "pad")
    # arpeggio 16ths - energetic
    for s in range(16):
        note = arp[s % len(arp)]
        vol = 0.16 if (s % 2 == 0) else 0.11
        add(NOTE[note], bar_start+s*sixteenth, sixteenth*1.6, vol, "pluck")
    # drums: kick 4-on-floor after 1st bar (build)
    if b >= 1:
        for k in range(4):
            kick(bar_start+k*beat, amp=0.85)
        # claps on 2 & 4
        clap(bar_start+beat); clap(bar_start+3*beat)
    # hats on offbeats
    hstart = 1 if b>=1 else 2
    for k in range(8):
        hat(bar_start+k*(beat/2)+beat/4, amp=0.16)

# gentle master bus: soft clip + fades
mix = np.tanh(mix*0.8)
# normalize
mix = mix/ (np.max(np.abs(mix))+1e-9) * 0.92
# fade in/out
fi = int(0.12*SR); fo = int(1.2*SR)
mix[:fi] *= np.linspace(0,1,fi)
mix[-fo:] *= np.linspace(1,0,fo)

# write stereo wav
stereo = np.stack([mix, mix], axis=1)
pcm = (stereo*32767).astype(np.int16)
out = "/tmp/claude-0/-home-user-partner-progress-app/6a2bffe6-4cea-5b69-81bb-95251557ed0e/scratchpad/music.wav"
with wave.open(out,"w") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print("wrote", out, "dur", len(mix)/SR)
