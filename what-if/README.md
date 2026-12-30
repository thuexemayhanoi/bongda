# Stickman Goals — What If?
 
50 first-person English fantasy football Shorts. The approved topic matrix is [here](../data/Stickman-Goals-50-Shorts-EN.xlsx). These scripts are a separate series from the real-match reenactments and Offside. Each includes seven timed story beats, with multiple cuts and animated actions within the beats.

## Production handoff

- Every episode is fiction. Label the opening and description accordingly. For the imagined star-coach episodes, use stylized stick figures, generic kits and the channel's approved English narration. Never present fictional dialogue or results as actual events, actual player speech, or endorsements. Use the channel's existing single US voice; do not imitate the real guests' voices.
- Reuse the existing Offside and Stickman Goals assets only where appropriate. For NQ03, use a stylized web-themed stick figure in the fictional parody, without copied artwork, official logos or any implication of endorsement.
- Reuse approved audio and SFX with verified provenance. Cue descriptions are requirements for editing, not claims that corresponding files already exist. Use original/licensed audio only.
- Read each episode's script.md for direction and script.json for machine-readable scene timing. read.txt is clean spoken text without speaker labels or cues. NQ identifiers do **not** belong to the current Offside Sxx workflow. No built-in adapter has been implemented.
- Target speed ~155 spoken words/minute, with action, reactions, sound and camera movement filling the remaining time. The existing faster Offside voice settings must be calibrated for this series. Measured TTS duration, subtitles and finished runtime must be verified, never padded with static frames. No TTS, sound, captions, thumbnails, renders or uploads have been performed.
- Preserve 1080×1920, 30 fps, 150–170 seconds. Keep text away from interface overlays. Mix to -14 LUFS using the repo standard, validate speech and sync, audio peaks, framing, continuity and QA >=7/10 using actual evidence. Generate captions from verified speech, not these estimated timestamps.
- Start with NQ43 (pilot #1). Map assets and adapt the current renderer to the JSON schema under a new namespace. Check existing jobs and artifacts first, record the checkpoint, and do not rerender verified outputs. Continue pilot order in index.csv after owner review. Link the corresponding real-match video only after confirming its actual public URL.
- Some premises share broad themes with Offside (moving goals, talking balls, future prediction, strange pitch and shirt rules). These are new first-person football stories with changed mechanisms and punchlines. Do not reuse an old script or upload an identical episode.

## Episode index

| ID | Title | Target | Spoken words | Related final |
|---|---|---:|---:|---:|
| NQ01 | [What If Messi Trained Me for 10 Years?](NQ01/script.md) | 02:30 | 279 | 2022 |
| NQ02 | [What If Pelé Coached Me One-on-One for 5 Years?](NQ02/script.md) | 02:35 | 272 | 1958 |
| NQ03 | [What If Spider-Man Taught Me to Play in Goal?](NQ03/script.md) | 02:35 | 279 | 2002 |
| NQ04 | [What If Ronaldo Taught Me to Jump?](NQ04/script.md) | 02:30 | 269 | 1998 |
| NQ05 | [What If I Borrowed Mbappé’s Speed?](NQ05/script.md) | 02:45 | 274 | 2018 |
| NQ06 | [What If Zidane Taught Me His Spin Move?](NQ06/script.md) | 02:45 | 282 | 2006 |
| NQ07 | [What If Beckham Taught Me to Bend It?](NQ07/script.md) | 02:30 | 281 | 1966 |
| NQ08 | [What If Neymar Taught Me to Nutmeg Anyone?](NQ08/script.md) | 02:35 | 277 | 1994 |
| NQ09 | [What If Haaland Taught Me Where to Stand?](NQ09/script.md) | 02:45 | 287 | 1982 |
| NQ10 | [What If I Borrowed Maradona’s Left Foot?](NQ10/script.md) | 02:50 | 288 | 1986 |
| NQ11 | [What If I Had 8 Arms in Goal?](NQ11/script.md) | 02:45 | 293 | 2002 |
| NQ12 | [What If I Could Read a Striker’s Mind?](NQ12/script.md) | 02:45 | 284 | 1994 |
| NQ13 | [What If My Gloves Were Magnets?](NQ13/script.md) | 02:35 | 296 | 2002 |
| NQ14 | [What If I Could Only Save Penalties With My Face?](NQ14/script.md) | 02:30 | 284 | 2006 |
| NQ15 | [What If My Shadow Played Keeper With Me?](NQ15/script.md) | 02:45 | 278 | 2010 |
| NQ16 | [What If I Saw Every Shot 3 Seconds Early?](NQ16/script.md) | 02:50 | 292 | 2022 |
| NQ17 | [What If My Gloves Wouldn’t Let Go?](NQ17/script.md) | 02:50 | 294 | 1990 |
| NQ18 | [What If I Were a 10-Meter Keeper?](NQ18/script.md) | 02:45 | 293 | 1998 |
| NQ19 | [What If I Swapped Places With the Ball?](NQ19/script.md) | 02:45 | 289 | 1994 |
| NQ20 | [What If I Took “Clean Sheet” Literally?](NQ20/script.md) | 02:50 | 302 | 1954 |
| NQ21 | [What If I Could Rewind One Shot?](NQ21/script.md) | 02:45 | 290 | 1994 |
| NQ22 | [What If I Turned Invisible When Offside?](NQ22/script.md) | 02:45 | 266 | 2014 |
| NQ23 | [What If I Could Freeze Time While Dribbling?](NQ23/script.md) | 02:35 | 289 | 1986 |
| NQ24 | [What If I Shrunk With Every Shot?](NQ24/script.md) | 02:35 | 295 | 1966 |
| NQ25 | [What If I Cloned Myself With Every Pass?](NQ25/script.md) | 02:45 | 291 | 2010 |
| NQ26 | [What If Cheers Powered My Shots?](NQ26/script.md) | 02:45 | 287 | 1950 |
| NQ27 | [What If My Strong Foot Switched Every Step?](NQ27/script.md) | 02:50 | 289 | 1974 |
| NQ28 | [What If I Only Scored With My Eyes Closed?](NQ28/script.md) | 02:45 | 293 | 1938 |
| NQ29 | [What If I Could Dribble Through Defenders?](NQ29/script.md) | 02:45 | 301 | 1970 |
| NQ30 | [What If I Had Extra Lives in a Shootout?](NQ30/script.md) | 02:35 | 289 | 2006 |
| NQ31 | [What If the Ball Argued With the Ref?](NQ31/script.md) | 02:50 | 303 | 1966 |
| NQ32 | [What If the Goal Ran Away From Me?](NQ32/script.md) | 02:40 | 297 | 2014 |
| NQ33 | [What If the Ball Doubled With Every Touch?](NQ33/script.md) | 02:40 | 287 | 1938 |
| NQ34 | [What If the Pitch Tilted With Every Goal?](NQ34/script.md) | 02:30 | 290 | 1954 |
| NQ35 | [What If the Offside Line Chased Me?](NQ35/script.md) | 02:50 | 298 | 2014 |
| NQ36 | [What If the Ref Spun a Wheel for Cards?](NQ36/script.md) | 02:30 | 287 | 1990 |
| NQ37 | [What If the Pitch Became a Foosball Table?](NQ37/script.md) | 02:45 | 284 | 1974 |
| NQ38 | [What If Every Goal Made Us Switch Teams?](NQ38/script.md) | 02:35 | 292 | 1978 |
| NQ39 | [What If the Ball Only Moved When I Sang?](NQ39/script.md) | 02:30 | 289 | 1966 |
| NQ40 | [What If VAR Could Read My Mind?](NQ40/script.md) | 02:50 | 294 | 2018 |
| NQ41 | [What If I Faced 3 Mbappés at Once?](NQ41/script.md) | 02:40 | 295 | 2022 |
| NQ42 | [What If My 80-Year-Old Self Was My Strike Partner?](NQ42/script.md) | 02:35 | 299 | 1970 |
| NQ43 | [What If I Replaced Messi in the 119th Minute?](NQ43/script.md) | 02:40 | 312 | 2022 |
| NQ44 | [What If I Played a World Cup Final in Slippers?](NQ44/script.md) | 02:45 | 303 | 1958 |
| NQ45 | [What If I Were a One-Man Wall?](NQ45/script.md) | 02:50 | 302 | 1990 |
| NQ46 | [What If I Marked an Invisible Striker?](NQ46/script.md) | 02:40 | 302 | 1978 |
| NQ47 | [What If I Took a Penalty on the Moon?](NQ47/script.md) | 02:50 | 297 | 1994 |
| NQ48 | [What If I Got Trapped Inside a Tactics Board?](NQ48/script.md) | 02:45 | 292 | 2010 |
| NQ49 | [What If I Played Against 11 Goalkeepers?](NQ49/script.md) | 02:40 | 297 | 2002 |
| NQ50 | [What If My Mom Was the Final Boss in Goal?](NQ50/script.md) | 02:45 | 319 | 2022 |
