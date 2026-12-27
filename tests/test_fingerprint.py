import numpy as np
from src.fingerprint import find_peaks, generate_fingerprints


def test_find_peaks_filters_and_sorts():
    # 1. Create a silent 50x50 spectrogram filled with -80 dB
    spec = np.full((50, 50), -80.0, dtype=np.float32)

    # 2. Plant test points: (freq_idx, time_idx)
    spec[10, 30] = -10.0  # Strong peak at time=30 (should be kept)
    spec[11, 30] = -20.0  # Weaker neighbor right next to it (should be ignored)
    spec[35, 10] = -15.0  # Strong peak at time=10 (should be kept, and come first!)
    spec[25, 25] = -50.0  # Below min_amplitude_db of -40 (should be ignored)

    # 3. Run find_peaks
    peaks = find_peaks(spec, neighborhood_size=(10, 10), min_amplitude_db=-40.0)

    # 4. Verify only the 2 true peaks are returned, sorted by time_idx
    assert peaks == [(35, 10), (10, 30)]

def test_generate_fingerprints_time_shift_invariance():
    # 1. Three peaks: (freq_idx, time_idx)
    peaks = [(10, 5), (20, 15), (30, 25)]

    # 2. Same pattern shifted forward by +100 time steps
    shifted_peaks = [(f, t + 100) for f, t in peaks]

    # 3. Generate fingerprints for both
    fp_original = generate_fingerprints(peaks, fan_value=15)
    fp_shifted = generate_fingerprints(shifted_peaks, fan_value=15)

    # 4. With 3 peaks, we expect 3 pairs: (0,1), (0,2), (1,2)
    assert len(fp_original) == 3
    assert len(fp_shifted) == 3

    # 5. Extract only the hashes and verify they are identical
    hashes_original = [h for h, _ in fp_original]
    hashes_shifted = [h for h, _ in fp_shifted]
    assert hashes_original == hashes_shifted

    # 6. Verify every anchor time shifted by exactly +100
    for (_, t_orig), (_, t_shift) in zip(fp_original, fp_shifted):
        assert t_shift - t_orig == 100