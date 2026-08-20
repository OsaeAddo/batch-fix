import sys
import argparse
from pathlib import Path

from rename_onepiece import collect_files, extract_episode, extract_metadata

GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
CYAN = "\033[96m"
RESET = "\033[0m"
BOLD = "\033[1m"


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
