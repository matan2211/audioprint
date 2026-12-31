import argparse
from pathlib import Path

from src.database import FingerprintDB
from src.recognizer import Recognizer


def build_parser() ->  argparse.ArgumentParser:
    """Create and configure the command-line argument parser."""
    parser = argparse.ArgumentParser(
        description="AudioPrint: Shazam-like audio fingerprinting CLI."
    )
    parser.add_argument(

        "--db",
        default="audioprint.db",
        help="Path to the SQLite database file (default: audioprint.db)",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    # Subcommand 1: index a song into the database
    index_parser = subparsers.add_parser(

        "index",
        help="Add a WAV song to the fingerprint database",
    )
    index_parser.add_argument("file", help="Path to the WAV file to index")
    index_parser.add_argument(
        "--name",
        default=None,
        help="Song name (defaults to the  filename without extension)",
    )

    # Subcommand 2: recognize a short clip
    recognize_parser = subparsers.add_parser(
        "recognize",
        help="Identify a song from a short WAV clip",
    )
    recognize_parser.add_argument("clip", help="Path to the WAV clip to identify")
    recognize_parser.add_argument (
        "--min-confidence",

        type=int,
        default=5,
        help="Minimum aligned matches required for a recognition (default: 5)",
    )

    return parser


def main() ->  None:
    parser = build_parser ()
    args = parser.parse_args( )

    db = FingerprintDB(args.db)

    recognizer = Recognizer(db)

    try:

        if args.command == "index":
            file_path = Path(args.file)
            if not file_path.exists() :
                print(f"Error: file not found: {file_path}")
                return

            song_name = args.name if args.name else file_path.stem
            song_id = recognizer.index_song(str(file_path), song_name)
            print(f"Indexed '{song_name}' (song_id={song_id})")

        elif  args.command == "recognize":
            clip_path = Path(args.clip)
            if not clip_path.exists():
                print(f"Error: file not found: {clip_path}")
                return

            result =  recognizer.recognize(
                str(clip_path),
                min_confidence=args.min_confidence,
            )

            if result is None:
                print("No match found.")
            else:
                print(
                    f"Match found: '{result['song_name']}' "
                    f"(confidence={result['confidence']}, offset={result['offset']})"
                )
    finally :
        db.close ()


if __name__ ==  "__main__":
    main()