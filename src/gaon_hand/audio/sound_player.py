from __future__ import annotations

import math
from pathlib import Path
import wave

import numpy as np
import sounddevice as sd

from gaon_hand.utils.paths import assets_dir


class SoundPlayer:
    def __init__(self) -> None:
        self._enabled = True
        self._sample_rate = 44100
        self._fallback_waveforms = {
            "hit": self._create_beep(frequency=780.0, duration_seconds=0.11, amplitude=0.28),
            "toss": self._create_beep(frequency=980.0, duration_seconds=0.13, amplitude=0.30),
            "strike": self._create_beep(frequency=520.0, duration_seconds=0.16, amplitude=0.42),
            "score": self._create_beep(frequency=1180.0, duration_seconds=0.26, amplitude=0.38),
            "win": self._create_beep(frequency=1320.0, duration_seconds=0.75, amplitude=0.38),
            "net": self._create_beep(frequency=360.0, duration_seconds=0.08, amplitude=0.24),
            "wall": self._create_beep(frequency=620.0, duration_seconds=0.07, amplitude=0.20),
            "fault": self._create_beep(frequency=240.0, duration_seconds=0.22, amplitude=0.32),
            "deuce": self._create_beep(frequency=880.0, duration_seconds=0.24, amplitude=0.28),
            "match_point": self._create_beep(frequency=1040.0, duration_seconds=0.24, amplitude=0.30),
            "restart": self._create_beep(frequency=760.0, duration_seconds=0.12, amplitude=0.24),
        }
        self._sounds = self._load_sound_assets()

    def play_hit(self) -> None:
        self.play("hit")

    def play_toss(self) -> None:
        self.play("toss")

    def play_strike(self) -> None:
        self.play("strike")

    def play_score(self) -> None:
        self.play("score")

    def play(self, sound_name: str) -> None:
        if not self._enabled:
            return
        waveform, sample_rate = self._sounds.get(
            sound_name,
            (self._fallback_waveforms[sound_name], self._sample_rate),
        )
        try:
            sd.play(waveform, sample_rate, blocking=False)
        except Exception as exc:
            self._enabled = False
            print(f"Audio disabled: {exc}")

    def _load_sound_assets(self) -> dict[str, tuple[np.ndarray, int]]:
        sound_dir = assets_dir() / "sounds" / "ver4"
        sounds: dict[str, tuple[np.ndarray, int]] = {}
        for sound_name in self._fallback_waveforms:
            sound_path = sound_dir / f"{sound_name}.wav"
            if not sound_path.exists():
                continue
            sounds[sound_name] = self._load_wav(sound_path)
        return sounds

    def _load_wav(self, path: Path) -> tuple[np.ndarray, int]:
        with wave.open(str(path), "rb") as wav_file:
            sample_rate = wav_file.getframerate()
            channels = wav_file.getnchannels()
            sample_width = wav_file.getsampwidth()
            frames = wav_file.readframes(wav_file.getnframes())

        if sample_width == 1:
            audio = np.frombuffer(frames, dtype=np.uint8).astype(np.float32)
            audio = (audio - 128.0) / 128.0
        elif sample_width == 2:
            audio = np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0
        elif sample_width == 4:
            audio = np.frombuffer(frames, dtype=np.int32).astype(np.float32) / 2147483648.0
        else:
            raise ValueError(f"Unsupported wav sample width: {path} ({sample_width} bytes)")

        if channels > 1:
            audio = audio.reshape(-1, channels)
        return audio.astype(np.float32), sample_rate

    def _create_beep(
        self,
        *,
        frequency: float,
        duration_seconds: float,
        amplitude: float,
    ) -> np.ndarray:
        sample_count = int(self._sample_rate * duration_seconds)
        samples = np.arange(sample_count, dtype=np.float32)
        envelope = np.linspace(1.0, 0.0, sample_count, dtype=np.float32)
        waveform = amplitude * envelope * np.sin(
            2 * math.pi * frequency * samples / self._sample_rate
        )
        return waveform.astype(np.float32)
