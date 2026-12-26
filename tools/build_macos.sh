#!/bin/sh
# Builds NeoGeoLauncher-<version>-macos-<arm64|x86_64>.zip (version from VERSION) from a clean Release build.
# Runs on macOS, for the processor of the build machine.
#
# Contents: "Neo Geo Launcher.app" with the launcher, m68krecomp, SDL2, librashader, the bundled shaders and
# font, the translation script and the runtime headers. No game data, no BIOS, no settings. The translation
# needs python3 and a C compiler: both come with Apple's Command Line Tools (xcode-select --install).
#
# The application is signed "ad hoc" only (Apple Silicon runs no unsigned code), without a developer ID and
# not notarized: the first start has to be allowed in System Settings, Privacy & Security.
#
#   tools/build_macos.sh               needs the Command Line Tools, cmake, pkg-config and cargo (Rust)
set -eu
[ "$(uname -s)" = Darwin ] || { echo "this script runs on macOS only" >&2; exit 1; }
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BUILD="$ROOT/build/macos"
STAGE="$ROOT/build/macos-app"
APP="$STAGE/Neo Geo Launcher.app"
C="$APP/Contents"
DEPS="$ROOT/build/deps"
VERSION="$(head -n1 "$ROOT/VERSION")"
ARCH="$(uname -m)"
OUT="$ROOT/build/NeoGeoLauncher-$VERSION-macos-$ARCH.zip"
JOBS="$(sysctl -n hw.ncpu)"
SDL_VERSION=2.32.10
SDL_SHA256=5f5993c530f084535c65a6879e9b26ad441169b3e25d789d83287040a9ca5165
export MACOSX_DEPLOYMENT_TARGET=11.0       # the first macOS for Apple Silicon; used by cmake, cc and cargo

# --- SDL2 from source: Homebrew's libraries run only on the macOS version of the build machine or newer ---
SDL="$DEPS/sdl2-macos-$ARCH-$SDL_VERSION"
SDL_SRC="$DEPS/SDL2-$SDL_VERSION"
mkdir -p "$DEPS"
if [ ! -f "$SDL_SRC/LICENSE.txt" ] || [ ! -f "$SDL/lib/pkgconfig/sdl2.pc" ]; then
    TGZ="$DEPS/SDL2-$SDL_VERSION.tar.gz"
    if [ ! -f "$TGZ" ]; then
        curl -fsSL -o "$TGZ.part" "https://github.com/libsdl-org/SDL/releases/download/release-$SDL_VERSION/SDL2-$SDL_VERSION.tar.gz"
        mv "$TGZ.part" "$TGZ"
    fi
    echo "$SDL_SHA256  $TGZ" | shasum -a 256 -c - >/dev/null
    rm -rf "$SDL_SRC" "$SDL" "$BUILD-sdl"
    tar -xzf "$TGZ" -C "$DEPS"
    cmake -S "$SDL_SRC" -B "$BUILD-sdl" -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX="$SDL" \
        -DCMAKE_C_FLAGS="-ffile-prefix-map=$SDL_SRC=SDL2" -DCMAKE_OBJC_FLAGS="-ffile-prefix-map=$SDL_SRC=SDL2" \
        -DSDL_SHARED=ON -DSDL_STATIC=OFF -DSDL_TEST=OFF >/dev/null
    cmake --build "$BUILD-sdl" -j"$JOBS"
    cmake --install "$BUILD-sdl" >/dev/null
fi

LIBRA="$("$ROOT/tools/build_librashader.sh")"

# --- launcher and translator ---
rm -rf "$BUILD" "$STAGE"
PKG_CONFIG_PATH="$SDL/lib/pkgconfig" cmake -S "$ROOT" -B "$BUILD" -DCMAKE_BUILD_TYPE=Release \
    -DNGL_REFERENCE_CPUS=OFF -DCMAKE_INSTALL_PREFIX=/ -DCMAKE_BUILD_RPATH="$SDL/lib" >/dev/null
cmake --build "$BUILD" -j"$JOBS" --target neogeo-launcher m68krecomp

# --- application bundle: the installed layout, programs in MacOS/, libraries in Frameworks/ ---
mkdir -p "$C/Frameworks" "$C/Resources"
DESTDIR="$C" cmake --install "$BUILD" >/dev/null
mv "$C/bin" "$C/MacOS"
rm -rf "$C/lib"
strip -x "$C/MacOS/neogeo-launcher" "$C/MacOS/m68krecomp"   # keeps the global symbols game libraries link to
cp -L "$SDL/lib/libSDL2-2.0.0.dylib" "$C/Frameworks/"
strip -x "$C/Frameworks/libSDL2-2.0.0.dylib"
cp "$LIBRA" "$C/Frameworks/librashader.dylib"
sed "s/@VERSION@/$VERSION/g" "$ROOT/packaging/macos/Info.plist" > "$C/Info.plist"
plutil -lint "$C/Info.plist" >/dev/null

ICONS="$BUILD/launcher.iconset"
mkdir -p "$ICONS"
icon() { sips -z "$1" "$1" "$ROOT/packaging/neogeo-launcher.png" --out "$ICONS/icon_$2.png" >/dev/null; }
icon 16 16x16; icon 32 16x16@2x; icon 32 32x32; icon 64 32x32@2x; icon 128 128x128; icon 256 128x128@2x; icon 256 256x256
iconutil -c icns -o "$C/Resources/neogeo-launcher.icns" "$ICONS"

# --- notices ---
DOC="$C/Resources/licenses"
mkdir -p "$DOC"
cp "$ROOT/README.md" "$ROOT/docs/MANUAL.md" "$C/Resources/"
notice() { cp "$2" "$DOC/$1" || { echo "missing licence file: $2" >&2; exit 1; }; }
notice neogeo-launcher-LICENSE "$ROOT/LICENSE"
notice neogeorecomp-LICENSE "$ROOT/third_party/neogeorecomp/LICENSE"
notice musashi-readme.txt "$ROOT/third_party/musashi/readme.txt"
notice chips-LICENSE "$ROOT/third_party/chips/LICENSE"
notice ymfm-LICENSE "$ROOT/third_party/ymfm/LICENSE"
notice libchdr-LICENSE.txt "$ROOT/third_party/libchdr/LICENSE.txt"
notice imgui-LICENSE.txt "$ROOT/third_party/imgui/LICENSE.txt"
notice lzma-sdk.txt "$ROOT/third_party/lzma/lzma-sdk.txt"
notice gekkonet-LICENSE "$ROOT/third_party/gekkonet/LICENSE"
notice zpp_bits-LICENSE "$ROOT/third_party/gekkonet/thirdparty/zpp/LICENSE"
notice libjuice-LICENSE "$ROOT/third_party/libjuice/LICENSE"
notice dr_mp3-LICENSE "$ROOT/third_party/dr_libs/LICENSE"
notice SDL2-LICENSE.txt "$SDL_SRC/LICENSE.txt"
notice librashader-LICENSE.md "$(ls "$ROOT"/build/deps/librashader-librashader-v*/LICENSE.md | head -1)"
for f in "$ROOT"/third_party/libchdr/deps/*/LICENSE*; do [ -f "$f" ] && cp "$f" "$DOC/libchdr-$(basename "$(dirname "$f")")-$(basename "$f")"; done

# --- checks: only system libraries from outside, nothing from the build machine ---
fail=0
for f in "$C"/MacOS/* "$C"/Frameworks/*; do
    bad="$(otool -L "$f" | tail -n +2 | awk '{print $1}' | grep -v -e '^/usr/lib/' -e '^/System/Library/' -e '^@rpath/' || true)"
    [ -z "$bad" ] || { echo "error: $(basename "$f") needs $bad" >&2; fail=1; }
done
if grep -rIl --binary-files=text -F "$HOME" "$APP"; then echo "error: home folder found in the files above" >&2; fail=1; fi
[ "$fail" = 0 ] || exit 1

# --- signature (inner code first) and package; ditto keeps the bundle intact ---
for f in "$C"/Frameworks/*.dylib "$C/MacOS/m68krecomp" "$APP"; do codesign --force --sign - "$f"; done
codesign --verify --deep --strict "$APP"
rm -f "$OUT"
ditto -c -k --keepParent "$APP" "$OUT"
echo "$OUT"
