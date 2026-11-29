#!/usr/bin/env bash
# test_move_verify.sh -- prove the move verification is not vacuous.
#
# The previous version reported "size-mismatched=0" while comparing nothing at all
# (`join` does not exist in this bash, and the pipeline's failure was swallowed).
# This test builds a tiny tree, breaks it in two different ways, and checks that the
# verification names both.
set -u
ROOT=/d/movetest
rm -rf "$ROOT" 2>/dev/null
mkdir -p "$ROOT/src/sub" "$ROOT/dst/sub"
echo "hello" > "$ROOT/src/a.txt"
echo "world" > "$ROOT/src/sub/b.txt"
cp -r "$ROOT/src/." "$ROOT/dst/"

TAB=$(printf '\t')
src_list=$(mktemp); dst_list=$(mktemp)

check() {
	( cd "$ROOT/src" && find . -type f -printf '%s\t%P\n' 2>/dev/null | sort -t"$TAB" -k2 ) > "$src_list"
	( cd "$ROOT/dst" && find . -type f -printf '%s\t%P\n' 2>/dev/null | sort -t"$TAB" -k2 ) > "$dst_list"
	missing=$(comm -23 <(cut -f2 "$src_list") <(cut -f2 "$dst_list") | wc -l)
	extra=$(comm -13 <(cut -f2 "$src_list") <(cut -f2 "$dst_list") | wc -l)
	mismatched=$(awk -F"$TAB" '
		FNR == NR { src[$2] = $1; next }
		{ if (($2 in src) && src[$2] != $1) n++ }
		END { print n+0 }
	' "$src_list" "$dst_list")
	mismatched_paths=$(awk -F"$TAB" '
		FNR == NR { src[$2] = $1; next }
		{ if (($2 in src) && src[$2] != $1) print $2 }
	' "$src_list" "$dst_list")
	echo "  missing=$missing size-mismatched=$mismatched extra=$extra  [$1]"
	[ -n "$mismatched_paths" ] && echo "      大小不同: $(echo "$mismatched_paths" | tr '\n' ' ')"
}

echo "=== 1) 完好的一棵树 -> 必须全 0"
check "identical"

echo "=== 2) 目标少一个文件 -> missing=1"
echo "only in the source" > "$ROOT/src/only-src.txt"
check "file missing at the destination"
rm -f "$ROOT/src/only-src.txt"

echo "=== 3) 目标有一个文件大小不同 -> size-mismatched=1"
echo "WORLD-AND-MUCH-LONGER-CONTENT" > "$ROOT/dst/sub/b.txt"
check "size differs"

echo "=== 4) 目标多一个陈旧文件 -> extra=1, 但不算失败"
echo "stale" > "$ROOT/dst/stale.txt"
check "stale extra file at the destination"

rm -f "$src_list" "$dst_list"
rm -rf "$ROOT"
