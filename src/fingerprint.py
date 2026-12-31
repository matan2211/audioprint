import numpy as np
import hashlib
from scipy.ndimage import maximum_filter

def find_peaks (spectrogram_db: np.ndarray, neighborhood_size: tuple[int, int] = (20,10), min_amplitude_db: float = -60.0,
)-> list [tuple[int, int]]:
    "find local maxima (peaks) in a dB_scaled spectrogram .  returns a list of (freq_idx, time_idx) tuples sorted by timee"
    local_max = maximum_filter(spectrogram_db, size=neighborhood_size)
    is_peak = (spectrogram_db == local_max) & (spectrogram_db>min_amplitude_db)

    freq_indices, time_indices = np.where(is_peak)
    peaks = list (zip(freq_indices.tolist(), time_indices.tolist()))
    peaks.sort(key=lambda peak: peak[1])

    return peaks

def generate_fingerprints(
        peaks: list[tuple[int, int]], fan_value: int = 15, min_time_delta: int =1, max_time_delta: int =200,
) -> list[tuple[str, int]]:
    """Generatee (ashe, anchor_time_idx)fingerprints from time-sorted peaks"""
    fingerprints: list[tuple[str, int]] = []

    for i in range(len(peaks)) :
        f1, t1 = peaks[i]

        for j in range (1, fan_value + 1) :
            if i+j >=len(peaks):
                break

            f2, t2 = peaks [i+j]
            dt = t2 - t1

            if dt>max_time_delta:
                break

            if dt>=min_time_delta:
                raw_key = f"{f1}|{f2}|{dt}"
                hash_value = hashlib.sha1(raw_key.encode("utf-8")).hexdigest()[:20]
                fingerprints.append((hash_value, t1))

    return fingerprints


