"""Run while writes are stopped. Use a new, private destination outside the app."""
import argparse
import hashlib
import json
import shutil
import sqlite3
from contextlib import closing
from pathlib import Path


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def inventory(folder):
    result = {}
    for path in folder.rglob("*"):
        if path.is_symlink():
            raise ValueError("Review symlink before backup")
        if path.is_file():
            result[str(path.relative_to(folder))] = digest(path)
    return result


def backup(root, target):
    media = root / "media"
    if target.is_relative_to(root) or not media.is_dir() or media.is_symlink():
        raise ValueError("Check source media and separate backup path")
    target.mkdir(mode=0o700, exist_ok=False)
    files = inventory(media)
    source = (root / "db.sqlite3").as_uri() + "?mode=ro"
    with closing(sqlite3.connect(source, uri=True)) as src, closing(
        sqlite3.connect(target / "db.sqlite3")
    ) as dst:
        src.backup(dst)
        if dst.execute("PRAGMA integrity_check").fetchall() != [("ok",)] or list(
            dst.execute("PRAGMA foreign_key_check")
        ):
            raise ValueError("Database verification failed")
        for name, in dst.execute("SELECT file FROM learning_material WHERE file != ''"):
            if name not in files:
                raise ValueError("A referenced attachment is missing")
    shutil.copytree(media, target / "media")
    if inventory(target / "media") != files or inventory(media) != files:
        raise ValueError("Media verification failed")
    manifest = {"db.sqlite3": digest(target / "db.sqlite3"), "media": files}
    (target / "verified.json").write_text(json.dumps(manifest, indent=2))
    print(f"SQLite OK, foreign keys OK, {len(files)} media files verified")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    backup(args.root.resolve(), args.target.resolve())
