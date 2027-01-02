#!/bin/bash
# Build Unicorn with unicorn-c28x.patch and put it in place of the installed one. Needs git, cmake, ninja and a C compiler; about 20 s.
# Does nothing if this version of the patch is installed already. UNICORN_SRC: where to build, /opt/lxp/unicorn unless set.
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
U=${UNICORN_SRC:-/opt/lxp/unicorn}
P=$(python3 -c 'import site; print(site.getsitepackages()[0])')/unicorn
W=$(sha256sum < "$HERE/unicorn-c28x.patch")
if [ "$(cat "$P/patch.sha256" 2>/dev/null)" = "$W" ]; then
    echo "up to date: $P"
    exit 0
fi
if [ -e "$U" ] && [ ! -f "$U/.lxp" ] && [ ! -d "$U/qemu/target/c28x" ]; then
    echo "$U exists and isn't ours: set UNICORN_SRC to another folder" >&2
    exit 1
fi
rm -rf "$U"
mkdir -p "$U"
cd "$U"
touch .lxp
git init -q
git fetch -q --depth 1 https://github.com/unicorn-engine/unicorn 7c5db94191defc1e04a4f66f4eb1220903cba837
git checkout -q FETCH_HEAD
git apply --whitespace=nowarn "$HERE/unicorn-c28x.patch"
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DUNICORN_ARCH="c28x;arm" -DUNICORN_BUILD_TESTS=OFF \
    -DCMAKE_SHARED_LINKER_FLAGS=-Wl,-Bsymbolic-functions > /dev/null     # its functions call each other directly: 2 to 4 % of the time
ninja -C build > build/ninja.log || { tail -30 build/ninja.log; exit 1; }
rm -rf "$P"
cp -r bindings/python/unicorn "$P"
mkdir -p "$P/lib" "$P/include"
cp build/libunicorn.so.2 "$P/lib/"
cp -r include/unicorn "$P/include/"                     # the emulators' C parts are compiled against these
python3 "$HERE/example.py"
echo "$W" > "$P/patch.sha256"
echo "installed: $P"
