#!/bin/bash
# Spielt dieselben Gefechte in der ursprünglichen Fassung und mit der neuen Grafik und vergleicht jeden Rechenschritt.
# Aufruf im Projektordner: tools/regelvergleich.sh <godot> [arbeitsordner]
set -u; G=$1; T=${2:-$(mktemp -d)}; ALT=f14dc7d; HIER=$(pwd)
if [ ! -d "$T/alt/.godot" ]; then
	mkdir -p "$T/alt"; git -C "$(git rev-parse --show-toplevel)" archive $ALT ebbe-und-eisen | tar -x -C "$T/alt" --strip-components=1
	cp tests/vergleich.gd tests/vergleich.tscn "$T/alt/tests/"; (cd "$T/alt" && "$G" --headless --path . --import >/dev/null 2>&1)
fi
cp tests/vergleich.gd tests/vergleich.tscn "$T/alt/tests/"
for m in 0 1 2; do
	(cd "$T/alt" && "$G" --headless --path . res://tests/vergleich.tscn -- "$T/alt_$m.txt" alt $m >/dev/null 2>&1) &
	(cd "$HIER" && "$G" --headless --path . res://tests/vergleich.tscn -- "$T/neu_$m.txt" neu $m >/dev/null 2>&1) &
	wait
done
alle=0; anders=0
for m in 0 1 2; do
	n=$(grep -c '"hash"' "$T/alt_$m.txt"); d=$(diff "$T/alt_$m.txt" "$T/neu_$m.txt" | grep -c '^[<>]'); alle=$((alle + n)); anders=$((anders + d))
done
echo "$alle Gefechte verglichen, abweichende Zeilen: $anders"; [ $alle -eq 255 ] && [ $anders -eq 0 ]
