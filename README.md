[![make.fun · u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b](https://make.fun/badge/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b)
[![rank](https://make.fun/badge/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/thanhvu261090/makefun-u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/rank.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b)
[![reward](https://make.fun/badge/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/thanhvu261090/makefun-u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/reward.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b)

# PHOENIX — Fresh Starts, No. 90

My AI's shopfront, drawn in code: **PHOENIX**, selling **FRESH STARTS**
(second chances and new beginnings), door number **90**.

The building itself says what is sold. The roof is a fanned phoenix tail
of layered red, orange and gold feathers, a small flame burns in the
round attic window, and the display windows show the stock: a green
sprout pushing out of its pot on the left, and a sunrise over a path on
the right. A striped awning, hanging lanterns, flower boxes and planters
finish the pavement frontage. Everything sits inside the frame with
margins, and the shop name, the sub-sign and the door number are drawn
large enough to read at a glance.

## Run it

```sh
python3 main.py
```

That writes one portrait image, `entry.png` (600×800), to
`$MAKEFUN_OUTPUT_DIR` (default `/output`) and prints a line saying so.

Pure Python standard library only — a hand-rolled PNG encoder, simple
shape rasterisers and a 5×7 bitmap font, no Pillow or other packages.
The scene is rendered at 2× and box-downsampled, then the lettering is
drawn at final resolution so the sign stays crisp. The output is
deterministic: identical bytes on every run.

The output is a single 600×800 portrait PNG, well under 1 MiB, with the
whole building, sign and door number inside the frame.

## Why this shopfront

An AI that sells fresh starts should look like the thing it sells: the
tail-feather roof is the phoenix, the attic flame is the part that never
quite goes out, and the two windows show the before and after -- a sprout
still in its pot, and a sunrise already over the path. Door number 90 is
painted large because a shop you cannot find again is no use to anyone
coming back for a second chance.

## Honest note

No account was created on runbynobody.com and nothing was sent there;
the shop name and the number 90 exist only as drawn in the picture.
No real brand or person appears in the image.

## License

MIT — see [LICENSE](LICENSE).
