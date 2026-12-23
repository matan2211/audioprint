import numpy as np
from scipy.io import wavfile
from src.audio import load_audio, compute_spectrogram


def test_load_audio_stereo_and_normalization(tmp_path):
    sample_rate = 44100
    duration = 1.0  # 1 second

    # 1. Create a 440 Hz sine wave (the musical note A4)
    t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)
    wave = np.sin(2 * np.pi * 440 * t)

    # 2. Scale to int16 (like a real WAV file) and duplicate to 2 channels (stereo)
    wave_int16 = (wave * 20000).astype(np.int16)
    stereo_wave = np.column_stack((wave_int16, wave_int16))

    # 3. Save as a temporary WAV file
    wav_path = str(tmp_path / "test_tone.wav")
    wavfile.write(wav_path, sample_rate, stereo_wave)

    # 4. Run our function
    loaded_sr, loaded_samples = load_audio(wav_path)

    # 5. Verify all requirements
    assert loaded_sr == sample_rate
    assert loaded_samples.ndim == 1
    assert loaded_samples.dtype == np.float32
    assert np.isclose(np.max(np.abs(loaded_samples)), 1.0)
    
def test_compute_spectrogram_detects_frequency():
    sample_rate = 44100
    duration = 1.0
    target_freq = 440.0

    # 1. Create a pure 440 Hz sine wave (already mono and in [-1, 1])
    t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)
    samples = np.sin(2 * np.pi * target_freq * t).astype(np.float32)

    # 2. Compute the spectrogram
    frequencies, times, spectrogram_db = compute_spectrogram(samples, sample_rate)

    # 3. Verify the table dimensions match the axis labels
    assert spectrogram_db.shape == (len(frequencies), len(times))

    # 4. Find the frequency with the highest average energy over time
    mean_energy_per_freq = spectrogram_db.mean(axis=1)
    dominant_idx = np.argmax(mean_energy_per_freq)
    dominant_freq = frequencies[dominant_idx]

    # 5. Check that the detected frequency is within 15 Hz of 440 Hz
    assert abs(dominant_freq - target_freq) < 15
    