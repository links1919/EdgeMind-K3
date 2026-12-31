"""Report host resources without collecting usernames, network IDs or serial numbers."""

import json
import platform
import shutil
from pathlib import Path

import psutil


def snapshot():
    memory = psutil.virtual_memory()
    disk = shutil.disk_usage(Path(__file__).resolve().parents[1])
    return {
        "system": platform.system(),
        "release": platform.release(),
        "machine": platform.machine(),
        "python": platform.python_version(),
        "logical_cpus": psutil.cpu_count(),
        "memory_total": memory.total,
        "memory_available": memory.available,
        "disk_total": disk.total,
        "disk_free": disk.free,
    }


if __name__ == "__main__":
    print(json.dumps(snapshot(), indent=2))
