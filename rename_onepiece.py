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


def main():
    parser = argparse.ArgumentParser(
        description="Rename One Piece episodes. Preserves metadata.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=f"""
Examples:
  # Preview all mkv files
  python {sys.argv[0]} *.mkv

  # Rename only specific files
  python {sys.argv[0]} file1.mkv file2.mkv --execute

  # Rename from a saved list
  python {sys.argv[0]} --from-file myfiles.txt --execute

  # Interactive picker (best for ~50 files)
  python {sys.argv[0]} --select --directory ./episodes --execute

  # Narrow glob (episodes 1100-1199 only)
  python {sys.argv[0]} "*E11*.mkv" --execute
        """
    )
    parser.add_argument('files', nargs='*', help='File paths or glob patterns')
    parser.add_argument('-d', '--directory', help='Directory to scan')
    parser.add_argument('--from-file', help='Text file with one path per line')
    parser.add_argument('--select', action='store_true',
                       help='Interactive numbered picker (requires --directory)')
    parser.add_argument('-e', '--execute', action='store_true',
                       help='Actually rename (default is dry-run)')
    parser.add_argument('--padding', type=int, default=4,
                       help='Zero-padding width (default: 4)')

    args = parser.parse_args()

    if args.select and not args.directory:
        print(f"{RED}Error: --select requires --directory{RESET}")
        sys.exit(1)

    sources = sum([bool(args.files), bool(args.directory),
                   bool(args.from_file), bool(args.select)])
    if sources == 0:
        parser.print_help()
        sys.exit(1)

    files = collect_files(args.files, args.directory, args.from_file, args.select)

    if not files:
        print(f"{YELLOW}No files found.{RESET}")
        sys.exit(0)

    operations, skipped = [], []

    for filepath in files:
        path = Path(filepath)
        episode = extract_episode(path.name)

        if episode is None:
            skipped.append((filepath, "No episode number found"))
            continue

        ep_str = str(episode).zfill(args.padding)
        meta = extract_metadata(path.name, episode)

        new_name = f"One Piece - {ep_str} {meta}{path.suffix}" if meta else f"One Piece - {ep_str}{path.suffix}"
        new_path = path.parent / new_name

        if path.name == new_name:
            skipped.append((filepath, "Already correct"))
            continue
        if new_path.exists() and new_path.resolve() != path.resolve():
            skipped.append((filepath, f"Collision: {new_name}"))
            continue

        operations.append((path, new_path))

    # Output
    print(f"\n{BOLD}One Piece Renamer{RESET}")
    print(f"{'='*70}\n")

    if operations:
        mode = "EXECUTING" if args.execute else "DRY RUN"
        print(f"{CYAN}{mode}:{RESET}\n")
        print(f"{'Current':<52} → {'New Name'}")
        print(f"{'-'*52}   {'-'*40}")
        for old, new in operations:
            o = old.name[:49] + "..." if len(old.name) > 52 else old.name
            n = new.name[:37] + "..." if len(new.name) > 40 else new.name
            print(f"{o:<52} → {GREEN}{n}{RESET}")
        print()

    if skipped:
        print(f"{YELLOW}Skipped:{RESET}")
        for f, r in skipped:
            print(f"  {Path(f).name:<48} {RED}({r}){RESET}")
        print()

    if not operations:
        sys.exit(0)

    if not args.execute:
        print(f"{BOLD}Dry run complete.{RESET} Add {CYAN}--execute{RESET} to rename.\n")
    else:
        success = sum(1 for o, n in operations if o.rename(n) or True)
        print(f"{GREEN}Renamed {success}/{len(operations)} files.{RESET}\n")


if __name__ == "__main__":
    main()