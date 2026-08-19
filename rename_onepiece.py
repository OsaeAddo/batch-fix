"""
One Piece Episode Renamer — Preserves Metadata

Renames to: "One Piece - {episode:04d} {metadata}{ext}"

Ways to select files:
  1. Explicit:      python script.py file1.mkv file2.mkv ...
  2. Glob:          python script.py "S01 E11*.mkv"
  3. File list:     python script.py --from-file list.txt
  4. Interactive:   python script.py --select --directory ./eps
"""

import os
import re
import sys
import glob
import argparse
from pathlib import Path

GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
CYAN = "\033[96m"
RESET = "\033[0m"
BOLD = "\033[1m"


def extract_episode(filename):
    """Extract episode number from various filename patterns."""
    name = os.path.basename(filename)

    # E#### (e.g., E1124)
    m = re.search(r'E(\d+)', name, re.IGNORECASE)
    if m:
        ep = int(m.group(1))
        if 1 <= ep <= 9999:
            return ep

    # "One Piece - ####"
    m = re.search(r'One Piece\s*-\s*(\d+)', name, re.IGNORECASE)
    if m:
        ep = int(m.group(1))
        if 1 <= ep <= 9999:
            return ep

    # Standalone 3-4 digit number
    m = re.search(r'(?<!\d)(\d{3,4})(?!\d)', name)
    if m:
        ep = int(m.group(1))
        if 1 <= ep <= 9999:
            return ep

    return None



    main()