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


def extract_metadata(filename, episode):
    """Keep quality tags, subtitles, codec info, etc."""
    name = os.path.basename(filename)
    name_no_ext = os.path.splitext(name)[0]
    ep_str = str(episode)

    # Strip episode identifier
    meta = re.sub(r'E\d+', '', name_no_ext, flags=re.IGNORECASE, count=1)
    meta = re.sub(r'(?<!\d)' + re.escape(ep_str) + r'(?!\d)', '', meta, count=1)

    # Strip show name and season
    meta = re.sub(r'One Piece', '', meta, flags=re.IGNORECASE)
    meta = re.sub(r'S\d+', '', meta, flags=re.IGNORECASE)

    # Clean up leftover separators
    meta = re.sub(r'^[ \-_.–—]+', '', meta)
    meta = re.sub(r'[ \-_.–—]+$', '', meta)
    meta = re.sub(r'\s+', ' ', meta).strip()

    return meta


def parse_selection(selection, max_num):
    """Parse '1,3,5-10,15' into indices."""
    indices = set()
    for part in selection.split(','):
        part = part.strip()
        if not part:
            continue
        if '-' in part:
            try:
                start, end = map(int, part.split('-', 1))
                indices.update(range(start, end + 1))
            except ValueError:
                continue
        else:
            try:
                idx = int(part)
                if 1 <= idx <= max_num:
                    indices.add(idx)
            except ValueError:
                continue
    return sorted(indices)


def collect_files(patterns, directory=None, from_file=None, select_mode=False):
    files = []

    if from_file:
        with open(from_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    files.append(line)

    elif select_mode and directory:
        all_files = sorted([f for f in os.listdir(directory)
                          if os.path.isfile(os.path.join(directory, f))])
        if not all_files:
            print(f"{YELLOW}No files in directory.{RESET}")
            sys.exit(0)

        print(f"\n{BOLD}Files in {directory}:{RESET}")
        for i, fname in enumerate(all_files, 1):
            print(f"  {CYAN}{i:>3}{RESET}. {fname}")

        print(f"\n{BOLD}Select files to rename:{RESET}")
        print("  Format: 1,3,5-10,15  |  'all' for everything  |  'q' to quit")
        sel = input("> ").strip()

        if sel.lower() in ('q', 'quit', 'exit'):
            sys.exit(0)
        if sel.lower() == 'all':
            files = [os.path.join(directory, f) for f in all_files]
        else:
            idxs = parse_selection(sel, len(all_files))
            files = [os.path.join(directory, all_files[i - 1]) for i in idxs]

    elif directory:
        files = [os.path.join(directory, f) for f in os.listdir(directory)
                if os.path.isfile(os.path.join(directory, f))]

    else:
        for pat in patterns:
            if os.path.isfile(pat):
                files.append(pat)
            else:
                files.extend(glob.glob(pat))

    # Deduplicate & validate
    seen = set()
    unique = []
    for f in files:
        if os.path.isfile(f):
            abs_p = os.path.abspath(f)
            if abs_p not in seen:
                seen.add(abs_p)
                unique.append(f)
    return sorted(unique)


