#!/bin/sh
# Starts crisp-mcp, downloading the release pinned in crisp-mcp.release on
# first use. The binary is kept in the plugin's data directory, and nothing
# runs unless its archive matches the pinned checksum.
#
# Standard output is the MCP channel: every message here goes to stderr.
set -eu

fail() {
    echo "crisp plugin: $*" >&2
    exit 1
}

here=$(cd "$(dirname "$0")" && pwd)
. "$here/crisp-mcp.release"

platform="$(uname -s) $(uname -m)"
case "$platform" in
    "Linux x86_64") target=x86_64-unknown-linux-gnu sha256=$sha256_x86_64_unknown_linux_gnu ;;
    "Linux aarch64") target=aarch64-unknown-linux-gnu sha256=$sha256_aarch64_unknown_linux_gnu ;;
    "Darwin arm64") target=aarch64-apple-darwin sha256=$sha256_aarch64_apple_darwin ;;
    *) fail "crisp-mcp has no released binary for $platform. Build it from source: https://github.com/justin13888/Crisp/blob/master/docs/mcp.md#from-source" ;;
esac

bin="${CLAUDE_PLUGIN_DATA:?is set by Claude Code}/bin"
binary="$bin/crisp-mcp-$version"

if [ ! -x "$binary" ]; then
    mkdir -p "$bin"
    # Beside the binary, so the move into place is atomic and two sessions
    # starting at once cannot see half a file.
    work=$(mktemp -d "$bin/download.XXXXXX")
    trap 'rm -rf "$work"' EXIT
    trap 'exit 1' HUP INT TERM
    archive="crisp-mcp-$target.tar.gz"
    echo "crisp plugin: downloading crisp-mcp $version for $target" >&2
    curl -fsSL --retry 2 --connect-timeout 10 -o "$work/$archive" "$base_url/$archive" >&2 ||
        fail "could not download $base_url/$archive"
    if command -v sha256sum >/dev/null; then
        actual=$(sha256sum "$work/$archive")
    else
        actual=$(shasum -a 256 "$work/$archive")
    fi
    [ "${actual%% *}" = "$sha256" ] ||
        fail "$archive does not match its pinned checksum; refusing to run it"
    tar -xzf "$work/$archive" -C "$work" crisp-mcp >&2
    chmod 755 "$work/crisp-mcp"
    mv -f "$work/crisp-mcp" "$binary"
    rm -rf "$work"
    trap - EXIT HUP INT TERM
fi

exec "$binary" "$@"
