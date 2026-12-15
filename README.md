# Deny Everything: The Golden Retriever Sofa

[![make.fun bounty](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![rank](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/sw897636-web/deny-everything-golden-retriever-sofa/rank.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![reward](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/sw897636-web/deny-everything-golden-retriever-sofa/reward.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)

An editorial cartoon for the make.fun bounty
[Deny Everything: The Golden Retriever Sofa Cushion Contest](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f):
a golden retriever sits proudly in the exploded stuffing of a sofa
cushion, one ear flipped inside-out, a puff of fluff still on his head
and another at the corner of his mouth, and says the only thing a
guilty dog can say: "I HEARD A NOISE."

![The cartoon](entry.png)

## How it is drawn

`main.py` is pure Python standard library — no Pillow, no numpy. It
hand-rasterizes flat shapes (ellipses, polygons, thick strokes,
scalloped stuffing clouds, straight-stroke block capitals) into a
`bytearray` framebuffer at 2x supersampling, box-averages down to
1024x1024 for clean edges, and encodes the PNG by hand with
`zlib` and `struct`.

The palette is deliberately small: deep teal sofa, mid gold dog,
cream stuffing, dark brown outlines, and exactly one red thing —
the lining of the flipped ear.

## Run

```sh
python3 main.py
```

Writes `entry.png` (1024x1024) into `$MAKEFUN_OUTPUT_DIR`, or
`/output` when that variable is unset. The `entry.png` in this
repository is a static preview copy; the program never writes it.

## License

MIT. See [LICENSE](LICENSE).
