"""Gera "Silent Night" (Noite Feliz, domínio público) em estilo caixinha de música.

Uso: python3 musica_noite_feliz.py saida.wav
"""
import sys
import wave

import numpy as np

SR = 44100
BPM = 80
BEAT = 60 / BPM
INTRO = 1.5  # segundos antes da melodia
TOTAL = 60.0

N = {"C3": 48, "D3": 50, "E3": 52, "F3": 53, "G3": 55, "A3": 57, "B3": 59,
     "C4": 60, "D4": 62, "E4": 64, "F4": 65, "G4": 67, "A4": 69, "B4": 71,
     "C5": 72, "D5": 74, "E5": 76, "F5": 77, "G5": 79}

# melodia (nota, duração em tempos) - compasso 3/4
MELODIA = [
    ("G4", 1.5), ("A4", .5), ("G4", 1), ("E4", 3),
    ("G4", 1.5), ("A4", .5), ("G4", 1), ("E4", 3),
    ("D5", 2), ("D5", 1), ("B4", 3),
    ("C5", 2), ("C5", 1), ("G4", 3),
    ("A4", 2), ("A4", 1), ("C5", 1.5), ("B4", .5), ("A4", 1),
    ("G4", 1.5), ("A4", .5), ("G4", 1), ("E4", 3),
    ("A4", 2), ("A4", 1), ("C5", 1.5), ("B4", .5), ("A4", 1),
    ("G4", 1.5), ("A4", .5), ("G4", 1), ("E4", 3),
    ("D5", 2), ("D5", 1), ("F5", 1.5), ("D5", .5), ("B4", 1),
    ("C5", 3), ("E5", 3),
    ("C5", 1.5), ("G4", .5), ("E4", 1),
    ("G4", 1.5), ("F4", .5), ("D4", 1),
    ("C4", 6),
]
# um acorde por compasso (3 tempos)
ACORDES = ["C", "C", "C", "C", "G", "G", "C", "C", "F", "F", "C", "C",
           "F", "F", "C", "C", "G", "G", "C", "C", "C", "G", "C", "C"]
NOTAS_ACORDE = {"C": ["C3", "G3", "E4"], "F": ["F3", "C4", "A3"], "G": ["G3", "D4", "B3"]}


def freq(n):
    return 440.0 * 2 ** ((N[n] - 69) / 12)


def sino(f, dur, vol):
    """Som de caixinha de música: parciais metálicas com decaimento."""
    t = np.arange(int(SR * dur)) / SR
    s = (np.sin(2 * np.pi * f * t) * np.exp(-t * 2.2)
         + 0.35 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 4)
         + 0.15 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 7)
         + 0.08 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 12))
    ataque = np.minimum(1, t / 0.004)
    return s * ataque * vol


def pad(f, dur, vol):
    """Fundo macio (tipo órgão suave) para os acordes."""
    t = np.arange(int(SR * dur)) / SR
    env = np.minimum(1, t / 0.4) * np.minimum(1, (dur - t) / 0.5).clip(0)
    s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2 * t)
    return s * env * vol


def main(saida):
    out = np.zeros(int(SR * (TOTAL + 2)))

    def add(sig, start):
        i = int(start * SR)
        n = min(len(sig), len(out) - i)
        if n <= 0:
            return
        out[i:i + n] += sig[:n]

    # introdução: arpejo suave
    for k, n in enumerate(["C4", "E4", "G4", "C5"]):
        add(sino(freq(n), 4, 0.25), k * 0.3)

    t = INTRO
    for n, d in MELODIA:
        add(sino(freq(n), max(d * BEAT + 1.5, 2.5), 0.5), t)
        t += d * BEAT
    fim_melodia = t

    for c, ac in enumerate(ACORDES):
        ini = INTRO + c * 3 * BEAT
        dur = 3 * BEAT if c < len(ACORDES) - 1 else TOTAL - ini
        for n in NOTAS_ACORDE[ac]:
            add(pad(freq(n), dur + 0.3, 0.07), ini)
        add(sino(freq(NOTAS_ACORDE[ac][0]), 3, 0.18), ini)

    # brilhinho final
    for k, n in enumerate(["C5", "E5", "G5"]):
        add(sino(freq(n), 4, 0.18), fim_melodia + 1 + k * 0.25)

    out = out[:int(SR * TOTAL)]
    fade = int(SR * 3)
    out[-fade:] *= np.linspace(1, 0, fade)
    out /= np.abs(out).max() * 1.1
    pcm = (out * 32767).astype(np.int16)
    with wave.open(saida, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print(saida, f"melodia termina em {fim_melodia:.1f}s")


if __name__ == "__main__":
    main(sys.argv[1])
