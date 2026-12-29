#!/bin/sh
# From big/M.png to everything in docs/. Usage: sh make/finish.sh CHROME
set -e
for m in 1 2 3 4 5 6 7 8 9 10 11 12; do
  convert "big/$m.png" -quality 90 "big/$m.jpg"
  convert "big/$m.png" -resize 900x -quality 85 "docs/$m.jpg"
done
python3 make/pages.py "$1"
