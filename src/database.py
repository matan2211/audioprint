import sqlite3

class FingerprintDB:
    """sqLite database for storing and asking questions on audio fingerprints"""

    def __init__(self, db_path: str = "audioprint.db") ->None:
        self.conn = sqlite3.connect (db_path)
        self._create_tables()

    def _create_tables(self) -> None:
        """Create songs and fingerprints tables, plus an index on hash."""
        cursor = self.conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS songs ( id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL)
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS fingerprints ( hash TEXT NOT NULL, song_id INTEGER NOT NULL, anchor_time INTEGER NOT NULL)
            """
        )

        cursor.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_fingerprints_hash
            ON fingerprints (hash)
            """
        )

        self.conn.commit()

    def add_song(
            self, song_name: str, fingerprints: list[tuple[str,int]],
    ) -> int:
        """save a song and all of its fingerprints, returning the new song_id"""
        cursor = self.conn.cursor ()

        cursor.execute (
            "INSERT INTO songs (name ) VALUES (?)",
            (song_name,),
        )

        song_id = cursor.lastrowid

        rows = [(h, song_id, anchor_time) for h, anchor_time in fingerprints]
        cursor.executemany (
            "INSERT INTO fingerprints (hash, song_id, anchor_time) VALUES (?,?,?)",
            rows,
        )
        self.conn.commit()
        return song_id

    def close(self) -> None:
        """close the database connection"""
        self.conn.close()

    def find_matches(
            
        self,
        hashes: list[str],
    ) -> list[tuple[str, int, int]]:
        
        """Look up all stored (hash, song_id, anchor_time) rows matching given hashes."""
        unique_hashes =  list(set(hashes))
        if not unique_hashes:
            return []

        cursor =  self.conn.cursor()
        matches: list[tuple[str, int, int]] = []
        batch_size = 900

        for i in range(0, len(unique_hashes), batch_size):
            batch = unique_hashes[i :  i + batch_size]
            placeholders = ",".join("?" for _  in batch)

            query = (
                f"SELECT hash, song_id, anchor_time FROM fingerprints "

                f"WHERE hash IN ({placeholders})"
            )
            cursor.execute(query , batch)
            matches.extend(cursor.fetchall () )

        return matches

    def get_song_name(self , song_id: int) ->  str | None:
        """Return the song name for a given song_id, or None if not found."""

        cursor = self.conn.cursor()
        cursor.execute("SELECT name FROM songs WHERE id = ?", (song_id,))
        row = cursor.fetchone()
        return row[0] if row else None
