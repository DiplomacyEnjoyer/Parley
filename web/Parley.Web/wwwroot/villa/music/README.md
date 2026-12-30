# The records of the gramophone

`library.json` lists 130 recordings (about 10 hours, 1.1 GB as the original MP3 files): station, title, composer, length, a fixed
volume factor (`gain`, aimed at -26 LUFS; the game applies it as plain gain, no filter, no compression), the address each is fetched from, and its licence.
They are not in git. `scripts/fetch-music.sh` downloads them into `files/` (the Dockerfile runs it); the game plays what it finds.
`"demo": true` marks the few small ones for the demo page (`--demo`).

Whose they are (checked on archive.org, 2026-12-28; the sound thread's notes are in project files `game-audio/round5/SOURCES.md`):

- **Chopin** (waltzes, nocturnes, mazurkas, preludes, impromptus): *Musopen Complete Chopin Collection*, archive.org item `musopen-chopin`, licence CC0 by the item's own metadata. The pianist is credited there as Aaron Dunn; per record not verified.
- **Schubert sonatas, string quartets, gentle orchestral pieces** (Grieg, Mendelssohn, Brahms, Mozart, Suk): the *Musopen Kickstarter Recordings* of 2012, archive.org item `MusopenKickstarterRecordings`, uploaded by Musopen's founder Aaron Dunn, licence CC0 (a sister item `musopen-dvd` carries the Public Domain Mark). The performers are not named in the file names; the DVD's own booklet may say.
- **Bach, Goldberg Variations**: *The Open Goldberg Variations*, item `The_Open_Goldberg_Variations-11823`, played by Kimiko Ishizaka, CC0, released by her.

Before an open-source release: confirm the performers of the Kickstarter recordings and that Musopen's own site agrees with the archive.org licence marks. Musopen's site did not state a licence on the page we could read.

The selection is deliberately calm: only slow and moderate movements; nothing whose volume swings by more than 17 LU; no scherzos, finales, polonaises or ballades.
