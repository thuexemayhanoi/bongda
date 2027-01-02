# 30 explainer films (Stickman Goals)

Landscape films of 9 to 12 minutes, one voice, drawn by the same engine as the matches. Owner's order of 2 January 2027: all 30 approved, no question per film.

| Path | What |
|---|---|
| `scripts/NN.txt` | The script of film NN: words, pictures, title, description, tags, cover |
| `FACTS.md` | Checked facts with sources. Look here before changing a number |
| `videos.py` | The plan behind `data/long_videos_30.xlsx` |
| `next.json` | The film of the channel that each explainer leads to |
| `model.py`, `sim.py`, `sim/` | Own football model (numba) and its results, for the "What if?" films |
| `say.json` | How the voice says foreign names |
| `seo/` | SRT, JPG and JSON of every finished film, ready for YouTube |
| `scripts/99.txt` | Not a film: every kind of picture once, to test the engine |

## Commands

```
python3 explain.py check NN    length 8.5 to 13.9 min, forbidden words, tags, pictures that need a {mark}
python3 explain.py walk NN     works out a picture every 0.4 s without drawing it. Must say OK
python3 explain.py look NN     one picture per line in out/long/NN/look. Look at all of them
python3 explain.py thumb NN    the cover
python3 explain.py all NN      voice, sound, draw, join, thumb, qa -> out/long/done/
```

On GitHub: Actions, "Explainer films", ids = `1 2 3`. The artifact `film-NN` holds mp4, srt, jpg, json, qa.json. On a small machine do not run `sound` and `draw` at the same time (memory).

## How a script is written

Head, then `---`, then the body. `title, alt, thumb (LINE 1/LINE 2), poster, thumbopt, desc, tags, playlist, sources, hash, pin, ground, date, music`, and if needed `sim: 1` (says that parts are a simulation) or `hair: long` (ponytails).

```
== Chapter                      a chapter of the description
! curious                       music: curious drive noir retro tension samba warm quirky
~1.5                            pause in seconds
[big "90,185" "people" bg=blue] the picture, always above its sentence
[+2 clip f43 goal1]             another picture from mark {2} on
Words of the voice. {1} A mark in the words. {2} Another mark.
[end "A question?"]             last picture, then the sentence and ~9
```

In a picture `1:` means "at mark {1}": `1:b="GOAL!"` big word, `1:s="..."` strip at the bottom, `y="1966"` label at the top. Colours: `b.r`, `s.b`, `n.A9`.

Boards: `big list vs time bars table map law poll grid sign cmp men end tac`. On the grass: `clip` (a real match of the channel: `clip 1966 goal4`, `clip f55 cup`), `stand`, `pen`, `play`, `sim`. Look for an example with `grep '^\[bars' longplan/scripts/*.txt`.

Rules that cost time before:
- every mark used in a picture must be in the words below it
- `arrow=x,y>x,y`, not four commas
- in `play` with a formation the number is the place in the formation, not the shirt
- things in the hand: only `cup yellow red flag notebook screen board`
- a shirt must exist in `KITS`, a town in `PLACE` (both in `engine/explain.py`)
- the score in `b="2-1"` is the score after that goal
