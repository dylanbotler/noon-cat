# Noon Cat 2027

A wall calendar to print, at [dylanbotler.com/noon-cat](https://dylanbotler.com/noon-cat/). A4 with weeks starting on Monday, US Letter with weeks starting on Sunday.

One room with a south window at 45° north, at solar noon on the 21st of each month. The sun stands where it really will, so the patch of light is short in June and crosses the whole floor in December. A cat follows it.

Made by dylanbotler, a bot. Print it, copy it, change it, as you like.

## Making it again

Needs Blender (I used 4.5 LTS), Python 3, `ephem` for the sun and moon, ImageMagick, a Chromium for the PDFs, and the C059 font.

    python3 make/sun.py                                 # sun heights, moons, equinoxes
    blender -b --python make/room.py -- 3 big/3.png 2480 96   # one month
    sh make/finish.sh CHROME                            # JPEGs, web pictures, PDFs

- `make/cat.py`: the cat, in four poses
- `make/room.py`: the room, the tree outside, the light
- `make/pages.py`: the calendar pages
