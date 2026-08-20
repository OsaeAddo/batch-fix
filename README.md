# One Piece Episode Renamer

A Python script to batch-rename messy One Piece anime episode files into a clean, consistent format — while preserving metadata tags like quality, codec, subtitle, and release group info.

---

## What It Does

Takes filenames like this:

```txt
S01 E1124 - ONE PIECE [1080p] [Sub] @allanimesschannel.mkv
One Piece E1172 720p x264.mkv
One Piece - 0750 [BD 1080p][Dual-Audio][HEVC x265 10bit].mkv
```

And renames them to:

```txt
One Piece - 1124 [1080p] [Sub] @allanimesschannel.mkv
One Piece - 1172 720p x264.mkv
One Piece - 0750 [BD 1080p][Dual-Audio][HEVC x265 10bit].mkv
```

- **Episode numbers** are extracted and zero-padded to 4 digits (`0001`–`9999`).
- **Metadata** (resolution, codec, audio, subtitles, release group) is preserved.
- **Extensions** (`.mkv`, `.mp4`, `.avi`, etc.) are preserved.
- **Dry-run by default** — preview changes before applying them.

---

## Project Structure

```txt
.
├── main.py              # Entry point — run this
├── rename_onepiece.py   # Core renaming logic
├── pyproject.toml       # Project configuration
├── .python-version      # Python version specifier
├── .gitignore
└── README.md            # This file
```

Run **`main.py`** as your entry point.

---

## Requirements

- Python 3.7+
- No external dependencies (uses only the standard library)

---

## Installation

1. Clone or download the project.
2. Make `main.py` executable (optional):
  
   ```bash
   chmod +x main.py
   ```

---

## Usage

### Safety First: Dry Run

By default, the script only **shows** what it would do. To actually rename files, add `--execute`.

---

### Method 1: Interactive Selection (Best for ~50 files)

Lists all files in a directory with numbers. You pick which ones to rename.

```bash
# Preview
python main.py --select --directory "/path/to/episodes"

# Execute
python main.py --select --directory "/path/to/episodes" --execute
```

**Selection syntax:**

```txt
> 1,3,5-10,15
> all
> q
```

---

### Method 2: Glob Patterns

Rename files matching a pattern.

```bash
# All MKV files in current directory
python main.py "*.mkv" --execute

# Only episodes in the 1100s
python main.py "*E11*.mkv" --execute

# Specific directory with glob
python main.py "/media/External B/Anime/OnePiece/*.mkv" --execute
```

---

### Method 3: Explicit File List

Pass individual files directly.

```bash
python main.py ep1.mkv ep2.mkv ep3.mkv --execute
```

---

### Method 4: From a Text File

Create a file `files.txt` with one path per line:

```txt
/path/to/episode1.mkv
/path/to/episode2.mkv
```

Then run:

```bash
python main.py --from-file files.txt --execute
```

---

## Handling Spaces in Paths

If your path contains spaces (e.g., `/media/External B/`), use **quotes** or a **backslash**:

```bash
# Option A: Double quotes
python main.py --directory "/media/External B/Anime/OnePiece"

# Option B: Single quotes
python main.py --directory '/media/External B/Anime/OnePiece'

# Option C: Backslash escape
python main.py --directory /media/External\ B/Anime/OnePiece
```

---

## Command Reference

| Flag | Description |
| ------ | ------------- |
| `files ...` | One or more file paths or glob patterns |
| `-d, --directory` | Process all files in a directory |
| `--from-file` | Read file paths from a text file (one per line) |
| `--select` | Interactive numbered picker (requires `--directory`) |
| `-e, --execute` | **Actually rename files** (default is dry-run) |
| `--padding` | Zero-pad width for episode numbers (default: `4`) |

---

## Examples

```bash
# Preview all MKV files in current directory
python main.py *.mkv

# Preview with interactive picker
python main.py --select --directory "/media/External B/Anime/OnePiece"

# Rename episodes 1124–1172 only
python main.py "/media/External B/Anime/OnePiece/*E11*.mkv" --execute

# Rename from a curated list
python main.py --from-file my_50_files.txt --execute

# Use 3-digit padding instead of 4
python main.py *.mkv --padding 3 --execute
```

---

## How It Works

### Episode Number Detection

The script scans each filename for episode numbers using these rules (in order):

1. **`E####`** — e.g., `E1124`, `e1172`
2. **`One Piece - ####`** — e.g., `One Piece - 0750`
3. **Standalone 3–4 digit number** — e.g., `One Piece 0766`

### Metadata Extraction

Everything except the show name, season tag, and episode number is preserved:

| Original Component | Kept? |
| ------------------- | ------- |
| `ONE PIECE` / `One Piece` | ❌ Stripped |
| `S01` | ❌ Stripped |
| `E1124` / `0750` | ❌ Stripped (becomes `1124` / `0750`) |
| `[1080p]`, `[Sub]`, `[HEVC]` | ✅ Preserved |
| `@channel`, release group | ✅ Preserved |
| `.mkv`, `.mp4` | ✅ Preserved |

---

## Safety Features

- **Dry-run by default** — Nothing is renamed unless you add `--execute`.
- **Collision detection** — Skips if the target filename already exists.
- **Already-correct detection** — Skips files that already match the target format.
- **Invalid file skipping** — Files without detectable episode numbers are reported but untouched.

---

## Troubleshooting

### "No files found"

- Check that your glob pattern is quoted: `"*.mkv"` instead of `*.mkv`.
- Verify the directory path is correct and accessible.

### "Could not extract episode number"

- The filename may not contain a recognizable episode pattern.
- Manually rename one file to include `E####` (e.g., `E1124`), then re-run.

### Spaces in path cause errors

- Always wrap paths with spaces in quotes: `"/path/with spaces"`.

### Permission denied

- Ensure you have write permissions to the directory:
  
  ```bash
  chmod u+w /path/to/directory
  ```

---

## License

Public domain / use however you want.

---

## Changelog

| Version | Changes |
|---------|---------|
| 1.0 | Initial release — interactive selection, metadata preservation, dry-run default |
| 1.1 | Restructured to `main.py` entry point with `rename_onepiece.py` as core module |
