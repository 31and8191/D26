#!/usr/bin/env python3
"""Check the retained D26 receipt or compare a replay with its fixed output."""

import argparse
import hashlib
from pathlib import Path
import re


# SHA-256 of the original solve.txt without its version line or wall_ms
# fields, joined with LF and one final newline.
RETAINED_OUTPUT_SHA256 = "487f58fd8af1d8a14754f65a34000b4666085fedce27c63c8b07d4a77e670497"
VERSION_FORMAT = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+")
TIMED_LINE = re.compile(r"(.+) wall_ms=[0-9]+")
STACK_WARNING = re.compile(
    r"\*\*\*\s+Warning: new maximum stack size = 512000000 "
    r"\([0-9]+(?:\.[0-9]+)? Mbytes\)\."
)


def check_output(directory, version):
    lines = (directory / "solve.txt").read_text(encoding="ascii").splitlines()
    version_line = f"VERSION [{', '.join(version.split('.'))}]"
    if not lines or lines[0] != version_line:
        raise ValueError(f"solve.txt must start with {version_line}")

    fixed_lines = []
    for line in lines[1:]:
        if line.startswith(("THUEINIT_COMPLETE ", "COMPLETE ")):
            match = TIMED_LINE.fullmatch(line)
            if match is None:
                raise ValueError(f"invalid elapsed-time field in solve.txt: {line}")
            line = match[1]
        fixed_lines.append(line)
    canonical_output = ("\n".join(fixed_lines) + "\n").encode("ascii")
    if hashlib.sha256(canonical_output).hexdigest() != RETAINED_OUTPUT_SHA256:
        raise ValueError("solve.txt differs from the retained output beyond version and timing")

    calls = [line for line in lines if line.startswith("THUE case=")]
    projected = (directory / "thue_calls.txt").read_text(encoding="ascii").splitlines()
    if calls != projected:
        raise ValueError("thue_calls.txt differs from the THUE rows in solve.txt")


def check_exit_receipt(directory):
    lines = (directory / "solve.time").read_text(encoding="ascii").splitlines()
    if not lines or lines[-1] != "Exit status: 0":
        raise ValueError("solve.time must end with Exit status: 0")
    diagnostics = [line.strip() for line in lines[:-1] if line.strip()]
    if diagnostics and (len(diagnostics) != 1 or STACK_WARNING.fullmatch(diagnostics[0]) is None):
        raise ValueError("solve.time contains an unexpected diagnostic or an additional exit status")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", nargs="?", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--gp-version", default="2.11.4", help="expected version banner (default: 2.11.4)")
    args = parser.parse_args()
    if not VERSION_FORMAT.fullmatch(args.gp_version):
        parser.error("--gp-version must have the form MAJOR.MINOR.PATCH")
    try:
        check_exit_receipt(args.directory)
        check_output(args.directory, args.gp_version)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Receipt check failed: {error}\n")
    print("Receipt matches the retained fixed output, indexed Thue rows, and successful exit.")


if __name__ == "__main__":
    main()
