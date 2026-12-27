from src.database import FingerprintDB


def test_add_songs_and_find_matches(tmp_path):
    db = FingerprintDB(str(tmp_path /  "test.db"))

    song1_id = db.add_song("Song A", [("hash_1", 10), ("hash_2", 20)])
    song2_id = db.add_song("Song B",  [("hash_2", 50), ("hash_3", 60)])

    # Verify song names (and a non-existent song_id)
    assert db.get_song_name(song1_id) == "Song A"
    assert db.get_song_name(song2_id) == "Song B"
    assert  db.get_song_name(999) is None

    # Search for hashes (hash_2 exists in BOTH songs; unknown_hash does not exist)
    matches = db.find_matches(["hash_1", "hash_2", "unknown_hash"])

    expected = {

        ("hash_1", song1_id, 10),
        ("hash_2", song1_id, 20),
        ("hash_2", song2_id, 50),
    }
    assert set(matches) == expected


    db.close()


def test_find_matches_empty_and_large_batch(tmp_path):
    db = FingerprintDB(str(tmp_path / "batch_test.db"))

    # Empty query should return an empty list without crashing

    assert db.find_matches([]) == []

    # Insert 1000 hashes (more than batch_size=900) and query all of them
    fingerprints = [(f"hash_{i}", i) for i in range(1000)]
    db.add_song("Long Song", fingerprints)
    

    all_hashes = [h for h, _ in fingerprints]
    matches = db.find_matches(all_hashes)
    assert len(matches) == 1000

    db.close()