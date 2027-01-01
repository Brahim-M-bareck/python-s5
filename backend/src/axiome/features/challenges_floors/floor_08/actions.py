"""Identifiants proposés et validés par le serveur (limite HTTP : 40 caractères)."""

WAIT = "wait"
ACTIVATE = "activate_station"
READ = "read_file"
GRANT = "grant_file_access"
PUBLISH = "publish_file"


def make(kind: str, key: str) -> str:
    return f"{kind}:{key}"
