from contextlib import closing
import shutil
import sqlite3
import tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    source = root / "state.db"
    staged = root / "staged"
    staged.mkdir()
    with closing(sqlite3.connect(source)) as writer:
        assert writer.execute("PRAGMA journal_mode=WAL").fetchone() == ("wal",)
        writer.execute("PRAGMA wal_autocheckpoint=0")
        writer.execute("CREATE TABLE config(key TEXT PRIMARY KEY, value TEXT NOT NULL)")
        writer.commit()
        writer.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        writer.execute("INSERT INTO config VALUES ('settings/config_v1', 'synthetic-revision')")
        writer.commit()
        shutil.copyfile(source, staged / source.name)
        shutil.copyfile(str(source) + "-wal", staged / "state.db-wal")
    shutil.copyfile(staged / source.name, root / "without-wal.db")
    with closing(sqlite3.connect(root / "without-wal.db")) as without_wal:
        assert without_wal.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
        assert without_wal.execute("SELECT value FROM config").fetchall() == []
    with closing(sqlite3.connect(staged / source.name)) as reader:
        assert reader.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
        with closing(sqlite3.connect(root / "snapshot.db")) as snapshot:
            reader.backup(snapshot)
            assert snapshot.execute("PRAGMA journal_mode=DELETE").fetchone() == ("delete",)
            assert snapshot.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
            assert snapshot.execute("SELECT value FROM config").fetchall() == [("synthetic-revision",)]
print("PASS: committed WAL data preserved; integrity_check alone missed the omitted revision.")
