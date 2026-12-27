# Penalty shoot-outs as tall films

30 real shoot-outs (17 World Cup, 13 European club finals), 1080 x 1920, 2:30 to 2:55, English, one voice.

| File | What |
|---|---|
| `matches.json` | who shot, in which order, how every kick ended, kits, light, source |
| `scripts_1.txt`, `scripts_2.txt`, `more.txt` | the words: one own text per match |
| `order.json` | order in which the films are meant to be published |
| `say.json` | how the voice says foreign names (subtitles keep the right spelling) |

`python3 shootout.py all c1-2005` makes one film; the workflow **Shoot-out films** makes them all. Every film comes with `.srt`, `.json` (title, description, tags, hashtags) and `.jpg`.

## Rules

- Order of kicks, takers and results are facts (Wikipedia pages of the matches; the World Cup kicks up to 2022 were compared with the jfjelstul/worldcup data set: no difference). How a kick was missed comes from match reports.
- `aim` is only filled in where a source says where the ball went; `?` means the film chooses, and the words must not claim it.
- Title, big words and description never say who won. The boards show only what has already happened.
- No names of voices or presenters: `scripts/namegate.py` and `scripts/check_script.py` check every line, every line is listened to.
- Kits are plain colours: no crests, no sponsors, no real trophy.

## A script

`T` title, `H` big words of the first seconds, `O` first line, `S` the match, `G` the goalkeepers, `1: before the kick | after the kick`, `+3` spoken over the replay of kick 3, `E` afterwards, `Q` last question, `N` place and date, `K` tags. In `more.txt` an `S` line is told between two kicks.
