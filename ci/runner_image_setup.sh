#!/bin/sh
# Install the pins that ci/runner_image.sh runs under, once for each set of pins, and hold a second caller until then.
# That script tests the interpreter of the pin directory from the host. venv writes it as a link into the image, which
# resolves to nothing there, so each run installed the pins again, and two at once broke each other's packages. The
# container replaces the link by a copy after a complete install, and the test then holds. The step stands outside the
# script because ci/runner_image_records.json binds the bytes of that file.
set -eu
cd "$(dirname "$0")/.."
cache=${XDG_CACHE_HOME:-$HOME/.cache}/gororoba-quantum/runner-image
mkdir -p "$cache"
exec 9>"$cache/setup.lock"
flock 9
# shellcheck disable=SC2016 # the container expands PYTHON
sh ci/runner_image.sh sh -c 'if [ -L "$PYTHON" ]; then cp -L "$PYTHON" "$PYTHON.part" && mv "$PYTHON.part" "$PYTHON"; fi' 9>&-
