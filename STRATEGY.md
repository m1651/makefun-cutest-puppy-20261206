# Strategy

The entry aims for instant, first-glance cuteness: one oversized round puppy
head fills the frame, with huge glossy eyes, long floppy caramel ears, rosy
cheeks, a small happy tongue, tiny paws with pink toe beans, and a heart-tag
collar. A caramel eye patch, a single curl of hair, and a butterfly that has
just landed on one ear give the puppy a distinctive, memorable character
without cluttering the composition.

Everything is drawn procedurally in `main.py` using only the Python standard
library. The scene is painted at twice its final 800x800 size from filled
ellipses, capsules, polygons, arcs and hearts, then averaged down, which
softens every edge (a simple form of anti-aliasing) without any imaging
library. A hand-written PNG encoder (zlib + struct) writes the single output
image to `/output/entry.png`. The pastel meadow, clouds, flowers, hearts and
sparkles keep the palette warm and storybook-like while leaving the puppy as
the unmistakable focal point.
