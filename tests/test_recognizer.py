import numpy as np
from scipy.io import wavfile

from src.database import FingerprintDB
from src.recognizer import Recognizer


def _make_melody(
    chords: list[tuple[float, float]],
    sample_rate: int = 44100,
    note_duration: float = 0.5,

) -> np.ndarray:
    """Synthesize a simple melody made of two-note chords with smooth envelopes."""
    n_samples = int(sample_rate * note_duration)
    t = np.linspace(0, note_duration, n_samples, endpoint=False)
    envelope = np.hanning(n_samples)

    segments = []
    for f1, f2 in chords:
        tone = 0.5 * (np.sin(2 * np.pi * f1 * t) + np.sin(2 * np.pi * f2 * t))
        segments.append(tone * envelope)

    return np.concatenate(segments).astype (np.float32)



def _save_wav(path: str, samples: np.ndarray, sample_rate: int = 44100) -> None:
    """Save normalized float samples to a 16-bit PCM WAV file."""

    clipped = np.clip(samples, -1.0, 1.0)
    wavfile.write(path, sample_rate, (clipped * 32767).astype(np.int16))


SONG_A_CHORDS = [

    (400, 950),  (500, 1200), (650, 1500), (450, 1100),
    (700, 1650), (550, 1350), (800, 1800), (480, 1050),
    (620, 1420), (750, 1720), (520, 1280), (680, 1580),
]

SONG_B_CHORDS = [
    (320, 880), (920, 1950), (380, 1150), (850, 1750),
    (420, 1380), (780,  1880), (350, 1020), (960, 2050),
    (460, 1460), (820, 1920), (390,  1240), (900, 1820),
]


def test_recognizer_identifies_noisy_clip_from_middle(tmp_path):
    sr = 44100
    song_a = _make_melody(SONG_A_CHORDS, sample_rate=sr)
    song_b = _make_melody(SONG_B_CHORDS, sample_rate=sr)

    song_a_path = str(tmp_path / "song_a.wav")
    song_b_path = str(tmp_path / "song_b.wav")

    clip_path = str(tmp_path /"clip.wav")

    _save_wav(song_a_path, song_a, sr)
    _save_wav(song_b_path, song_b, sr)

    # Cut a 3-second clip from the middle of Song A (1.5s to 4.5s) and add noise
    clip = song_a[int(1.5 * sr) : int(4.5 * sr)]
    rng = np.random.default_rng(42 )
    noisy_clip = clip + rng.normal(0.0, 0.05, size=len(clip)).astype(np.float32)
    _save_wav(clip_path, noisy_clip, sr)

    # Index both songs and run recognition

    db = FingerprintDB(str(tmp_path / "test.db"))
    recognizer = Recognizer (db)
    song_a_id = recognizer.index_song(song_a_path, "Song A")
    recognizer.index_song(song_b_path, "Song B")

    result = recognizer.recognize(clip_path)

    assert result is not None

    assert result["song_id"] == song_a_id
    assert result["song_name"] == "Song A"
    assert result["confidence"] >= 5
    assert result["offset"] > 0

    db.close ()


def test_recognizer_returns_none_for_unknown_song (tmp_path):
    sr = 44100
    song_a_path = str(tmp_path  / "song_a.wav")
    unknown_path = str(tmp_path / "unknown.wav")

    _save_wav(song_a_path, _make_melody(SONG_A_CHORDS, sample_rate=sr), sr)
    _save_wav(unknown_path, _make_melody(SONG_B_CHORDS, sample_rate=sr), sr)

    db = FingerprintDB(str(tmp_path / "unknown_test.db"))

    recognizer = Recognizer(db)
    recognizer.index_song(song_a_path, "Song A")

    # Song B was never indexed, so recognize should return None
    assert recognizer.recognize( unknown_path) is None

    db.close()