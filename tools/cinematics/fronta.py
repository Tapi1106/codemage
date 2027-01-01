"""Pořadník na Blender: na jednom stroji renderuje víc pomocníků a každý Blender bere 1–3 GB paměti. Místo v pořadníku je
zamčený soubor ve společné dočasné složce; zámek drží operační systém, takže se uvolní i po pádu nebo ukončení procesu."""
from __future__ import annotations

import contextlib
import os
import tempfile
import time
from pathlib import Path

FOLDER = Path(os.environ.get("CINE_QUEUE", Path(tempfile.gettempdir()) / "codemage_blender"))
SLOTS = int(os.environ.get("CINE_SLOTS", "3"))


def _lock(handle) -> bool:
    try:
        if os.name == "nt":
            import msvcrt
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except OSError:
        return False


@contextlib.contextmanager
def slot(short: bool = False, slots: int = SLOTS):
    """Počká na volné místo a drží ho do konce bloku. První místo je jen pro krátké běhy (snímky na zkoušku, --dry), aby
    nečekaly na dlouhé rendery."""
    FOLDER.mkdir(parents=True, exist_ok=True)
    allowed = range(slots) if short or slots == 1 else range(1, slots)
    started, told = time.monotonic(), False
    while True:
        for n in allowed:
            handle = open(FOLDER / f"misto_{n}.lock", "a+b")
            handle.seek(0)
            if _lock(handle):
                try:
                    yield n
                finally:
                    handle.close()
                return
            handle.close()
        if not told and time.monotonic() - started > 20:
            print("  čekám na volné místo pro Blender (renderuje někdo jiný)…", flush=True)
            told = True
        time.sleep(1.0)
