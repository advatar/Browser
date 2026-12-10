#!/bin/sh
# Diagnostic only: model a slow cold engine start, then run the real pinned Chromium.
sleep "${GWEC_DIAG_LAUNCH_DELAY:-3}"
exec "${GWEC_DIAG_CHROMIUM:?path to pinned Chromium}" "$@"
