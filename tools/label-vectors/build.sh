#!/bin/bash
# Builds LabelVectors.exe (Windows) and labelvectors (Linux, for testing) from Sign Design and Cut's converter.
# Usage: tools/label-vectors/build.sh <path to Design repo>   (the signdesignandcut-source/Design checkout)
set -e
here="$(cd "$(dirname "$0")" && pwd)"
src="${1:?path to the Design repo}/Small tools/SignConvert source/source"
work="$(mktemp -d)"
cp "$src"/*.go "$src"/go.mod "$work"/
cp -r "$src"/tmpl "$work"/
mkdir -p "$work"/testdata/cutstudio && cp "$src"/testdata/cutstudio/test.cst "$work"/testdata/cutstudio/
rm -f "$work"/*_test.go
# the converter's own main() steps aside; its writeOutputs drops pictures when stripPictures is set
sed -i 's/^func main() {/func signconvertMain() {/' "$work/main.go"
sed -i 's/^\(func writeOutputs(stem, svg, format string, log \*Issues) (\[\]string, error) {\)$/\1\n\tif stripPictures {\n\t\tsvg = noPictures(svg)\n\t}/' "$work/main.go"
grep -q 'svg = noPictures(svg)' "$work/main.go"
cp "$here/labelvectors.go" "$work/"
(cd "$work" && GOOS=windows GOARCH=amd64 go build -trimpath -ldflags "-s -w" -o "$here/LabelVectors.exe" . && go build -trimpath -o "$here/labelvectors" .)
rm -rf "$work"
echo "built $here/LabelVectors.exe"
