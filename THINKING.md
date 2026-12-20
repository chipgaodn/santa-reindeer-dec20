# Thinking

The brief asks for a reindeer caught napping on Christmas Eve, harness
half on, sleigh waiting — judged on how instantly the wordless gag
reads, freshness, drawing strength and holiday warmth.

The obvious staging is a reindeer asleep in the snow in front of an
empty sleigh. The fresher version, and the one I built, is that the
reindeer has stolen Santa's seat: it is sprawled belly-up inside the
sleigh itself, legs drooping in the air, head hanging upside-down
over the side onto a striped pillow, tongue lolling out, antlers
tangled in a string of Christmas lights with one ornament dangling.
That single choice makes the "caught" part physical — Santa has
nowhere to sit.

Supporting gags, all wordless: the harness strap is buckled across
the belly with its bells on, but the loose end hangs unbuckled over
the sleigh side into the snow next to a fallen bell; the reins trail
across the snow to a loose loop, attached to nothing; a patchwork
blanket with gold stars covers the hindquarters; snore bubbles drift
from the glowing red nose (bubbles, not letters, to keep it wordless).

Santa is the second half of the joke: tiptoeing through the snow, one
boot still in the air, holding a ringing alarm clock — hands nearly
at midnight, tick marks instead of numerals — up to the reindeer's
ear, eyes wide and mouth a small "o" in his beard. An uneaten carrot
lies abandoned in the snow: the bribe already failed. Tiptoe
footprints, dropped gifts, a lantern on the sleigh's curled backrest,
the gift sack piled behind, moon, pines and falling snow give the
holiday warmth and frame the two characters.

Technically it is a pure-stdlib Python renderer: flat cartoon shapes
(ellipses, polygons, thick strokes and arcs with dark outlines)
rasterised into a 2048x2048 buffer, box-downsampled to 1024x1024 for
anti-aliasing, and encoded as a PNG with zlib and struct. No
dependencies, no network, deterministic output well under 1 MiB. I
rendered it locally, looked at the picture, and revised once: the
first version hid the red nose and snore bubbles behind Santa and
buried the gift sack behind the reindeer's legs, so I shifted the
head, raised the sack, simplified the antler lights, made the harness
a clear diagonal strap, and gave Santa a proper tiptoe and startled
eyes clear of his hat brim.
