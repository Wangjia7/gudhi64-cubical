#!/usr/bin/env bash
# Build and test in a disposable directory. The input checkout stays intact.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
source_tree=$(cd "$1" && pwd)
python_bin=$(command -v "${PYTHON:-python3}")
build=$(mktemp -d "${TMPDIR:-/tmp}/gudhi64.XXXXXXXX")
trap 'rm -rf -- "$build"' EXIT
test -f "$source_tree/src/python/gudhi/cubical_complex.pyx"
if test -e "$source_tree/.git"; then
    head=$(git -C "$source_tree" rev-parse HEAD)
    if test "$head" != "0e59e57118ebb8679b790cf195a836d161385fe4"; then
        echo "Use the pinned GUDHI release commit (see README)." >&2
        exit 2
    fi
fi
mkdir "$build/upstream"
cp -R "$source_tree/src" "$build/upstream/"
cp "$source_tree/LICENSE" "$build/LICENSE"
cp -R "$here/src/gudhi64" "$here/setup.py" "$build/"
export GUDHI_SOURCE="$build/upstream"
cd "$GUDHI_SOURCE"
git apply --check "$here/patches/gudhi-3.10.1-index64.patch"
git apply "$here/patches/gudhi-3.10.1-index64.patch"
cd "$build"
include=()
for d in "$GUDHI_SOURCE"/src/*/include; do include+=("-I$d"); done
if [[ -n "${BOOST_INCLUDEDIR:-}" ]]; then include+=("-I$BOOST_INCLUDEDIR"); fi
"${CXX:-c++}" -std=c++17 -O1 -fsanitize=undefined -fno-sanitize-recover=undefined \
    "${include[@]}" "$here/tests/index_test.cpp" -o index_test
./index_test
"$python_bin" setup.py bdist_wheel --dist-dir "$here/dist"
