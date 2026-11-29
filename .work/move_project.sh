#!/usr/bin/env bash
# move_project.sh -- relocate the duckbench-rir project to the secondary drive.
#
# Why: the primary drive (C:) was 95% full, which risks pagefile paging stalls during long runs.
# The user supplied a second NTFS volume (D:) with 931 GB free.
#
# Windows-specific pitfalls this script has to survive (all found the hard way):
#  1. MSYS bash rewrites arguments that look like paths: robocopy's /E /NFL /NDL switches would
#     become C:/Program Files/Git/E ... so the switches are protected with
#     MSYS2_ARG_CONV_EXCL='*' and both paths are passed in native Windows form.
#  2. You cannot delete a directory that a process has as its current working directory: the
#     rm -rf would fail halfway and leave half a tree. So the removal runs from OUTSIDE the
#     source tree.
#  3. COPY first, VERIFY (file count + total bytes + a working git), and only then delete the
#     source -- a half-copied repo is worse than a full one.
#
# Usage:
#   bash .work/move_project.sh [--remove] [--dest D:/duckbench-rir]
#        (without --remove: copy + verify only; the source is left untouched)
set -u

SRC="$(cd "$(dirname "$0")/.." && pwd)"
DEST="D:/duckbench-rir"
REMOVE=0
while [ $# -gt 0 ]; do
	case "$1" in
	--remove) REMOVE=1 ;;
	--dest) shift; DEST="$1" ;;
	esac
	shift
done

# native Windows form for the tools that need it (robocopy), and a POSIX form for the rest.
# NOTE: this shell is Git Bash for Windows -- it has NEITHER cygpath NOR `pwd -W`, so the
# conversion is done by hand (/c/foo -> C:/foo). Getting this wrong silently produces an
# empty source path and a robocopy usage error instead of a copy.
to_win() {
	local p="$1"
	case "$p" in
	[A-Za-z]:*|/*) : ;;
	esac
	if [ -d "$p" ]; then
		p="$(cd "$p" && pwd)"
	fi
	printf '%s' "$p" | sed -E 's#^/([A-Za-z])/(.*)$#\1:/\2#; s#^/([A-Za-z])$#\1:/#'
}
SRC_POSIX="$SRC"
SRC_WIN="$(to_win "$SRC")"
DEST_WIN="$(to_win "$DEST")"

# robocopy answers a usage error with rc=0 in some paths, so the guard that actually
# matters is the file-count/byte-count reconciliation below. Still: refuse to start
# when the paths are not in a form robocopy can read -- an empty source path produces
# "no files copied" and a zero-byte destination, which only the reconciliation catches.
for p in "$SRC_WIN" "$DEST_WIN"; do
	case "$p" in
	[A-Za-z]:/*|[A-Za-z]:\\*) : ;;
	*) echo "[move] not a Windows path: '$p' (robocopy needs X:/... or X:\\...)" >&2; exit 1 ;;
	esac
done

echo "[move] source : $SRC_POSIX"
echo "[move] dest   : $DEST"
echo "[move] remove source afterwards: $([ "$REMOVE" = 1 ] && echo YES || echo no)"

if [ ! -d "$DEST" ]; then
	mkdir -p "$DEST" || { echo "[move] cannot create $DEST" >&2; exit 1; }
fi

# --- copy ---
if command -v robocopy >/dev/null 2>&1; then
	MSYS2_ARG_CONV_EXCL='*' robocopy "$SRC_WIN" "$DEST_WIN" /E /COPY:DAT /DCOPY:DAT /R:1 /W:1 /NFL /NDL /NP /NJH /NJS
	rc=$?
	if [ "$rc" -ge 8 ]; then
		echo "[move] robocopy failed rc=$rc" >&2
		exit 1
	fi
else
	cp -a "$SRC_POSIX/." "$DEST/" || { echo "[move] cp failed" >&2; exit 1; }
fi

# --- verify: every file of the SOURCE must exist in the destination with the same size ---
# Note the direction: the destination may legitimately hold EXTRA files (a previous copy
# of files that have since been deleted in the source -- the CLI's staging area does that).
# What must never happen is a file missing or truncated at the destination, so that is what
# is checked. An exact count comparison is the wrong test here: it fails on stale leftovers
# and on any file the source writes while the copy runs.
count_files() { find "$1" -type f 2>/dev/null | wc -l; }
bytes() { find "$1" -type f -printf '%s\n' 2>/dev/null | awk '{s+=$1} END {print s+0}'; }
sc=$(count_files "$SRC_POSIX"); dc=$(count_files "$DEST")
sb=$(bytes "$SRC_POSIX"); db=$(bytes "$DEST")
echo "[move] files  : source=$sc dest=$dc"
echo "[move] bytes  : source=$sb dest=$db"

src_list=$(mktemp); dst_list=$(mktemp)
( cd "$SRC_POSIX" && find . -type f -printf '%s\t%P\n' 2>/dev/null | sort -t"$(printf '\t')" -k2 ) > "$src_list"
( cd "$DEST" && find . -type f -printf '%s\t%P\n' 2>/dev/null | sort -t"$(printf '\t')" -k2 ) > "$dst_list"

missing=$(comm -23 <(cut -f2 "$src_list") <(cut -f2 "$dst_list") | wc -l)
extra=$(comm -13 <(cut -f2 "$src_list") <(cut -f2 "$dst_list") | wc -l)
# same path, different size. This is done in ONE awk pass over both lists: `join` is not
# available in this bash, and a pipeline that silently produces nothing makes the check
# vacuous -- the previous version reported "0 mismatches" while comparing nothing at all.
mismatched=$(awk -F"$(printf '\t')" '
	FNR == NR { src[$2] = $1; next }
	{ if (($2 in src) && src[$2] != $1) n++ }
	END { print n+0 }
' "$src_list" "$dst_list")
mismatched_paths=$(awk -F"$(printf '\t')" '
	FNR == NR { src[$2] = $1; next }
	{ if (($2 in src) && src[$2] != $1) print $2 }
' "$src_list" "$dst_list" | head -20)
echo "[move] check  : missing=$missing size-mismatched=$mismatched (extra files at the destination: $extra)"
if [ "$missing" != "0" ] || [ "$mismatched" != "0" ]; then
	echo "[move] VERIFY FAILED -- source left intact" >&2
	comm -23 <(cut -f2 "$src_list") <(cut -f2 "$dst_list") | head -20 | sed 's/^/[move]   missing: /'
	[ -n "$mismatched_paths" ] && echo "$mismatched_paths" | sed 's/^/[move]   size differs: /'
	exit 1
fi
rm -f "$src_list" "$dst_list"

# --- git sanity + the venv must still work at the new location ---
if command -v git >/dev/null 2>&1; then
	(cd "$DEST" && git status --short >/dev/null 2>&1 && echo "[move] git: the copy is a working repo") \
		|| echo "[move] WARNING: git status failed in the copy"
fi
VENV_PY="$DEST/duck-rl/.venv/Scripts/python.exe"
if [ -f "$VENV_PY" ]; then
	# a Windows venv resolves its base from the neighbouring pyvenv.cfg, so it usually survives a
	# move; the activate scripts do NOT (they hardcode VIRTUAL_ENV) -- we never use them.
	# NOTE: do not use /tmp for the scratch file here: in this bash /tmp is not a stable path
	# across processes, so the file the interpreter wrote was not readable afterwards and the
	# check silently produced an empty result.
	venv_out=$(mktemp)
	if "$VENV_PY" -c "import sys; print('    venv ok:', sys.prefix)" > "$venv_out" 2>&1; then
		echo "[move] venv: $(cat "$venv_out")"
	else
		echo "[move] WARNING: the venv does not run at the new location; rebuild it there:"
		echo "         cd $DEST/duck-rl && uv sync   (the base python stays on C:)"
		cat "$venv_out"
	fi
	rm -f "$venv_out"
else
	echo "[move] note: no .venv at the destination (was the source missing one too?)"
fi

if [ "$REMOVE" = 1 ]; then
	echo "[move] removing the source (verified copy in place)"
	# step OUT of the source tree first: Windows locks the CWD of a running process, and a
	# half-deleted tree is worse than none
	cd "$DEST" || exit 1
	rm -rf "$SRC_POSIX" || { echo "[move] source removal failed" >&2; exit 1; }
	echo "[move] done: project now lives at $DEST"
else
	echo "[move] copy verified; re-run with --remove to delete the source"
fi
