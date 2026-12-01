#!/usr/bin/env bash
# Fetch a pinned Buildroot release (shallow git clone).
# Usage: fetch-buildroot.sh <version> <dest-dir>
set -euo pipefail
VERSION="${1:?buildroot version}"
DEST="${2:?destination dir}"
URL="${BUILDROOT_GIT_URL:-https://gitlab.com/buildroot.org/buildroot.git}"

if [ -d "${DEST}/.git" ]; then
    current=$(git -C "${DEST}" describe --tags --exact-match 2>/dev/null || true)
    if [ "${current}" = "${VERSION}" ]; then
        echo "Buildroot ${VERSION} already present in ${DEST}"
        exit 0
    fi
    echo "ERROR: ${DEST} contains Buildroot '${current}', expected ${VERSION}." >&2
    echo "       Run 'make distclean' and try again." >&2
    exit 1
fi

echo "Fetching Buildroot ${VERSION} from ${URL}"
for i in 1 2 3 4; do
    if git -c advice.detachedHead=false clone --quiet --depth 1 \
           --branch "${VERSION}" "${URL}" "${DEST}"; then
        exit 0
    fi
    echo "clone failed, retrying in $((i * 5))s..." >&2
    rm -rf "${DEST:?}"
    sleep $((i * 5))
done
echo "ERROR: could not fetch Buildroot" >&2
exit 1
