# Ways of shooting, one Short each

`skills.txt` holds one block for each film:

- `@ id`, `T:` title, `H:` big words of the first seconds (lines separated by `/`), `K:` keywords
- `V:` how it is played: `move` (engine/skills.py, engine/shots.py), `scene` penalty | freekick | open | corner, place of the ball `x y`, target `ty z`, seconds in the air `te`, `high`, `curl`, `path` wobble | dip, goalkeeper `gk` wrong | late | still | rush | near, `wall`, `jump`, `man`, `pre`
- `O:` first sentence, then `1:` `2:` `3:` = words | text on the picture | part of the body or `ball` `gk` `wall` | second of the kick (0 = the ball is hit)
- `B:` flight of the ball | two lines on the picture, `M:` the usual mistake | text | how it ends (over wide caught legs wall lying short block back miss fake), `X:` where it was seen, `Q:` question

`python3 skillshort.py all panenka` makes one film. Examples of real goals only where the fact is well documented; the picture never claims to show the real goal.
