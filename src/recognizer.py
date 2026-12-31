from collections import Counter, defaultdict

from src.audio import  compute_spectrogram, load_audio
from src.database import FingerprintDB
from src.fingerprint import find_peaks,generate_fingerprints


class Recognizer:

    """End-to-end audio indexing and song recognition engine."""

    def __init__(self, db: FingerprintDB) -> None:
        self.db = db

    def _extract_fingerprints(self, file_path: str) -> list[tuple[str, int]]:
        """Run the full pipeline: audio -> spectrogram -> peaks -> fingerprints."""
        sample_rate, samples = load_audio(file_path)
        _, _, spectrogram_db = compute_spectrogram(samples, sample_rate)
        peaks = find_peaks(spectrogram_db)
        return generate_fingerprints(peaks)

    def index_song(self, file_path: str, song_name: str) -> int:
        """Extract fingerprints from an audio file and store them in the DB."""
        fingerprints = self._extract_fingerprints(file_path)
        return self.db.add_song(song_name, fingerprints)

    def recognize(
        self,
        clip_path: str,
        min_confidence: int = 5,
    ) -> dict | None:
        """Identify a song from a short audio clip using offset alignment."""
        clip_fingerprints = self._extract_fingerprints(clip_path)
        if not clip_fingerprints:
            return None

        # Map each hash in the clip to all time positions where it appeared
        clip_hash_times: dict[str, list[int]] =  defaultdict(list)

        for h, t_clip in clip_fingerprints:
            clip_hash_times[h].append(t_clip)

        # Fetch all matching rows from the database
        matches =  self.db.find_matches(list(clip_hash_times.keys()))
        if not matches:
            return None

        # Vote for (song_id, time_offset) pairs
        offset_counts: Counter[tuple[int, int]] = Counter()
        for h, song_id, t_db in matches:
            for t_clip in clip_hash_times[h]:
                offset = t_db - t_clip
                offset_counts[( song_id, offset)] += 1

        # Pick the (song_id, offset) pair with the highest number of aligned votes
        (best_song_id, best_offset), confidence = offset_counts.most_common(1)[0]

        if confidence < min_confidence:
            return None

        song_name = self.db.get_song_name(best_song_id)
        return  {
            
            "song_id": best_song_id,
            "song_name": song_name,
            "confidence": confidence,
            "offset": best_offset,
        }