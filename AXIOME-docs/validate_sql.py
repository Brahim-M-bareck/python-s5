"""Execute documentary DDL assertions in a disposable local PostgreSQL cluster.

Never connects to DATABASE_URL or an existing server. Requires local server
binaries and a non-root user. This is not a game or restoration test.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main() -> None:
    if os.geteuid() == 0:
        raise SystemExit("Run as a non-root user; initdb rejects root.")
    pg_config = shutil.which("pg_config")
    if not pg_config:
        raise SystemExit("PostgreSQL server tools missing (pg_config).")
    bindir = Path(subprocess.check_output([pg_config, "--bindir"], text=True).strip())
    for name in ("initdb", "pg_ctl", "psql"):
        if not (bindir / name).is_file():
            raise SystemExit(f"Missing PostgreSQL server binary: {bindir / name}")
    subprocess.run([str(bindir / "psql"), "--version"], check=True)
    base = Path("/tmp/opencode")
    base.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="axiome-doc-sql-", dir=base) as temp:
        directory = Path(temp)
        data = directory / "data"
        socket = directory / "socket"
        socket.mkdir(mode=0o700)
        subprocess.run([str(bindir / "initdb"), "-D", str(data), "-A", "trust", "-U", "axiome_docs",
                        "--no-locale", "-E", "UTF8"], check=True, stdout=subprocess.DEVNULL)
        control = [str(bindir / "pg_ctl"), "-D", str(data)]
        try:
            subprocess.run(control + ["-l", str(directory / "server.log"), "-w", "start",
                                      "-o", f"-p 5432 -k {socket} -c listen_addresses=''"], check=True)
            subprocess.run([str(bindir / "psql"), "-X", "-h", str(socket), "-p", "5432",
                            "-U", "axiome_docs",
                            "-d", "postgres", "-v", "ON_ERROR_STOP=1",
                            "-f", str(ROOT / "database/schema.sql"),
                            "-f", str(ROOT / "database/check_schema.sql")], check=True)
        finally:
            if (data / "postmaster.pid").exists():
                subprocess.run(control + ["-m", "fast", "-w", "stop"], check=True)
    print("OK : DDL + 8 assertions SQL ; cluster temporaire arrêté et supprimé.")
    print("Aucune DB existante, migration applicative ou restauration de partie testée.")


if __name__ == "__main__":
    main()
