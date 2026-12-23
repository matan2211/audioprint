from pathlib import Path              
import matplotlib.pyplot as plt
import numpy as np
from scipy import signal 
from scipy.io import wavfile

def load_audio (file_path: str) -> tuple[int, np.ndarray]:
    """load a WAV file, covert to mono and normalize to [-1.0, 1.0]"""
    sample_rate, samples = wavfile.read(file_path)

    #convert to float32
    samples = samples.astype(np.float32)

    #convert stereo to mono
    if samples.ndim == 2:
        samples = samples.mean(axis=1)

    #normalize amplitude to [-1.0, 1.0]
    max_val = np.max(np.abs(samples))
    if max_val>0:
        samples = samples/max_val

    return sample_rate, samples

def compute_spectrogram(
        samples: np.ndarray, sample_rate:int, window_size: int =4096,
        overlap_ratio: float=0.5
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """compute a decibel-scaled spectrogram from mono audio samples"""
    noverlap = int(window_size*overlap_ratio)
    frequencies, times, power_spec = signal.spectrogram(samples, fs=sample_rate, window="hann", nperseg=window_size, noverlap=noverlap)

    spectrogtam_db = 10*np.log10(power_spec + 1e-10)

    return frequencies, times, spectrogtam_db

def plot_spectrogram(
    frequencies: np.ndarray,
    times: np.ndarray,
    spectrogram_db: np.ndarray,
    output_path: str,
    max_freq: float = 5000.0,
) -> None:
    """Plot and save a spectrogram as a PNG image."""
    # Make sure the destination folder (e.g., "docs/") exists
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)

    plt.figure(figsize=(10, 4))
    plt.pcolormesh(times, frequencies, spectrogram_db, shading="auto", cmap="inferno")
    plt.ylim(0, max_freq)
    plt.colorbar(label="Power (dB)")
    plt.xlabel("Time (s)")
    plt.ylabel("Frequency (Hz)")
    plt.title("Audio Spectrogram")
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()


if __name__ == "__main__":
    sr = 44100
    t = np.linspace(0, 1.0, sr, endpoint=False)

    # Create 3 separate 1-second notes: 440 Hz, 880 Hz, 1320 Hz
    note_1 = np.sin(2 * np.pi * 440 * t)
    note_2 = np.sin(2 * np.pi * 880 * t)
    note_3 = np.sin(2 * np.pi * 1320 * t)

    # Glue them one after another into a 3-second melody
    melody = np.concatenate([note_1, note_2, note_3]).astype(np.float32)

    freqs, times, spec_db = compute_spectrogram(melody, sr)
    plot_spectrogram(freqs, times, spec_db, "docs/spectrogram_demo.png", max_freq=2000)
    print("Saved spectrogram to docs/spectrogram_demo.png")