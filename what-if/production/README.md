# What If isolated production

This namespace is separate from `films/`, `matches/`, `main` and the host's bulk long-video jobs. Approved source matrix and 50 scripts stay unchanged. `production-scenes.json` files adapt specific cuts to verified Offside assets; `render.py` sends the cuts to the existing unmodified renderer and writes exact spoken SRT + four/five-word JPG + English SEO JSON + video. `bootstrap.sh` restores local dependencies. No paid API, no external licensed material, no names of voices.

- First pilot NQ43; inspect sheet, thumbnail, actual video and ASR/technical report. Technical PASS is not yet editorial visual QA.
- `HF_HUB_DISABLE_XET=1 .venv/bin/python what-if/production/render.py NQ43 --jobs 3`
- outputs `out/what-if/release/NQ43/`; evidence `out/what-if/NQ43/{sheet.jpg,asr.json,test.json}`. Renders do not upload on their own.
- QA then schedule once per day at 18:45 America/New_York, earliest available consecutive start, exact channel UC5x3IlILcBvV7seQwmFNJ8w. User does not require individual approvals. Avoid duplicate uploads; preserve existing publication and long video jobs. Report after all 50 verified.
