#!/bin/sh
set -eu
umask 077
cd -P "$(dirname "$0")"
exec python3.12 -I -B -X utf8 desktop.py
