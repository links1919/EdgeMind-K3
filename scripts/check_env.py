"""Check CLI prerequisites without installing third-party packages."""

import argparse
import platform
import sys
from importlib.util import find_spec


def is_riscv(machine):
    return machine.lower().startswith("riscv")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-riscv", action="store_true")
    parser.add_argument("--require-web", action="store_true")
    args = parser.parse_args()
    arch = platform.machine()
    missing = [name for name in ("fastapi", "pydantic", "uvicorn", "psutil") if find_spec(name) is None]
    supported = sys.version_info >= (3, 10)
    print(f"Python: {platform.python_version()} (requires 3.10+)")
    print(f"OS: {platform.system()} {platform.release()} | architecture: {arch}")
    print("RISC-V:", "detected" if is_riscv(arch) else "not detected (PC mode)")
    print("Web packages:", "missing " + ", ".join(missing) if missing else "found")
    if not supported or (args.require_riscv and not is_riscv(arch)) or (args.require_web and missing):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
