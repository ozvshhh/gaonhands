from __future__ import annotations

import math
from pathlib import Path
import wave

import numpy as np


SAMPLE_RATE = 44100
OUTPUT_DIR = Path(__file__).resolve().parents[1] / "assets" / "sounds" / "ver4"


def main() -> int:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    sounds = {
        "hit": make_hit(),
        "toss": make_toss(),
        "strike": make_strike(),
        "score": make_score(),
        "win": make_win(),
        "net": make_net(),
        "wall": make_wall(),
        "fault": make_fault(),
        "deuce": make_deuce(),
        "match_point": make_match_point(),
        "restart": make_restart(),
    }
    for name, waveform in sounds.items():
        write_wav(OUTPUT_DIR / f"{name}.wav", waveform)
        print(f"generated {OUTPUT_DIR / f'{name}.wav'}")
    return 0


def sine(frequency: float, duration: float, amplitude: float = 1.0) -> np.ndarray:
    samples = np.arange(int(SAMPLE_RATE * duration), dtype=np.float32)
    return amplitude * np.sin(2.0 * math.pi * frequency * samples / SAMPLE_RATE)


def sweep(start_frequency: float, end_frequency: float, duration: float, amplitude: float = 1.0) -> np.ndarray:
    sample_count = int(SAMPLE_RATE * duration)
    t = np.linspace(0.0, duration, sample_count, endpoint=False, dtype=np.float32)
    frequencies = np.linspace(start_frequency, end_frequency, sample_count, dtype=np.float32)
    phase = 2.0 * math.pi * np.cumsum(frequencies) / SAMPLE_RATE
    return amplitude * np.sin(phase)


def envelope(length: int, attack: float = 0.01, release: float = 0.08) -> np.ndarray:
    env = np.ones(length, dtype=np.float32)
    attack_len = max(1, int(SAMPLE_RATE * attack))
    release_len = max(1, int(SAMPLE_RATE * release))
    env[: min(attack_len, length)] = np.linspace(0.0, 1.0, min(attack_len, length), dtype=np.float32)
    env[-min(release_len, length) :] *= np.linspace(1.0, 0.0, min(release_len, length), dtype=np.float32)
    return env


def decay(length: int, power: float = 2.5) -> np.ndarray:
    return np.linspace(1.0, 0.0, length, dtype=np.float32) ** power


def mix(*waves: np.ndarray) -> np.ndarray:
    max_len = max(len(wave) for wave in waves)
    result = np.zeros(max_len, dtype=np.float32)
    for wave in waves:
        result[: len(wave)] += wave.astype(np.float32)
    return normalize(result)


def note_sequence(notes: list[tuple[float, float, float]], gap: float = 0.015) -> np.ndarray:
    chunks: list[np.ndarray] = []
    gap_samples = np.zeros(int(SAMPLE_RATE * gap), dtype=np.float32)
    for frequency, duration, amplitude in notes:
        tone = sine(frequency, duration, amplitude) * envelope(int(SAMPLE_RATE * duration), attack=0.006, release=0.04)
        chunks.append(tone)
        chunks.append(gap_samples)
    return normalize(np.concatenate(chunks))


def noise_burst(duration: float, amplitude: float = 1.0, seed: int = 1) -> np.ndarray:
    rng = np.random.default_rng(seed)
    samples = rng.uniform(-1.0, 1.0, int(SAMPLE_RATE * duration)).astype(np.float32)
    return amplitude * samples * decay(len(samples), power=4.0)


def normalize(waveform: np.ndarray, peak: float = 0.85) -> np.ndarray:
    max_abs = float(np.max(np.abs(waveform))) if waveform.size else 0.0
    if max_abs <= 0.0:
        return waveform.astype(np.float32)
    return (waveform / max_abs * peak).astype(np.float32)


def make_hit() -> np.ndarray:
    body = sine(520.0, 0.09, 0.65) * decay(int(SAMPLE_RATE * 0.09), power=2.8)
    click = sine(1240.0, 0.035, 0.25) * decay(int(SAMPLE_RATE * 0.035), power=3.0)
    return mix(body, click)


def make_toss() -> np.ndarray:
    up = sweep(620.0, 1180.0, 0.18, 0.65) * envelope(int(SAMPLE_RATE * 0.18), attack=0.008, release=0.08)
    sparkle = sine(1560.0, 0.08, 0.18) * decay(int(SAMPLE_RATE * 0.08), power=2.0)
    return mix(up, np.pad(sparkle, (int(SAMPLE_RATE * 0.07), 0)))


def make_strike() -> np.ndarray:
    thump = sine(170.0, 0.12, 0.55) * decay(int(SAMPLE_RATE * 0.12), power=1.8)
    slap = noise_burst(0.08, amplitude=0.55, seed=13)
    snap = sine(760.0, 0.07, 0.35) * decay(int(SAMPLE_RATE * 0.07), power=2.3)
    return mix(thump, slap, snap)


def make_score() -> np.ndarray:
    return note_sequence(
        [
            (784.0, 0.10, 0.52),
            (988.0, 0.10, 0.54),
            (1175.0, 0.16, 0.58),
        ],
        gap=0.02,
    )


def make_win() -> np.ndarray:
    melody = note_sequence(
        [
            (523.25, 0.12, 0.45),
            (659.25, 0.12, 0.45),
            (783.99, 0.14, 0.50),
            (1046.5, 0.32, 0.58),
        ],
        gap=0.025,
    )
    harmony = np.pad(sine(261.63, 0.78, 0.16) * envelope(int(SAMPLE_RATE * 0.78), attack=0.02, release=0.22), (0, 0))
    return mix(melody, harmony)


def make_net() -> np.ndarray:
    return mix(
        sine(260.0, 0.08, 0.5) * decay(int(SAMPLE_RATE * 0.08), power=2.2),
        noise_burst(0.045, amplitude=0.28, seed=21),
    )


def make_wall() -> np.ndarray:
    return sine(420.0, 0.065, 0.45) * decay(int(SAMPLE_RATE * 0.065), power=2.6)


def make_fault() -> np.ndarray:
    first = sine(220.0, 0.11, 0.46) * envelope(int(SAMPLE_RATE * 0.11), attack=0.006, release=0.045)
    second = sine(180.0, 0.15, 0.52) * envelope(int(SAMPLE_RATE * 0.15), attack=0.006, release=0.065)
    return mix(first, np.pad(second, (int(SAMPLE_RATE * 0.12), 0)))


def make_deuce() -> np.ndarray:
    return note_sequence([(740.0, 0.08, 0.45), (740.0, 0.08, 0.45), (980.0, 0.16, 0.50)], gap=0.025)


def make_match_point() -> np.ndarray:
    pulse = note_sequence([(880.0, 0.07, 0.45), (1175.0, 0.17, 0.55)], gap=0.035)
    return pulse


def make_restart() -> np.ndarray:
    return sweep(540.0, 920.0, 0.12, 0.42) * envelope(int(SAMPLE_RATE * 0.12), attack=0.004, release=0.05)


def write_wav(path: Path, waveform: np.ndarray) -> None:
    waveform = normalize(waveform, peak=0.82)
    pcm = np.clip(waveform, -1.0, 1.0)
    pcm = (pcm * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(SAMPLE_RATE)
        wav_file.writeframes(pcm.tobytes())


if __name__ == "__main__":
    raise SystemExit(main())
