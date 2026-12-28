# How many people fit in one place

Measured 2026-12-28 with simulated players on a four-core server machine. Nothing here was run on a real headset
or a real home network.

| | 7 | 10 | 17 | Room |
|---|---|---|---|---|
| Voice lines each person holds | 6 | 9 | 16 | the browser has no fixed limit |
| Work for voices, share of one core of this machine, everybody talking | 31% | 41% | 69%, now 49% | unknown for a headset |
| Sent by each person, everybody talking | 303 kbit/s | 455 | 814, now 394 | home upload |
| Drawing in a headset (emulator, villa): calls / triangles a frame | 174 / 339,000 | not run | 194 / 532,000 | Meta's targets for a busy scene: Quest 3 200-300 / 1.3-1.8 million, Quest 2 80-200 / 0.75-1 million |
| Server: share of one core / sent out | 2.6% / 49 KB/s | 3.7% / 106 KB/s | 5.6% / 322 KB/s | Railway's free machine is fine |
| Space for each person round the table, standing 2.7 m from its middle (calculated) | 2.4 m | 1.7 m | 1.0 m | about 1.5 m feels private |
| Your partner's voice against all the others, everybody in pairs round the table (calculated) | 5 dB louder | 1 dB louder | 2 dB quieter | |
| The same, spread over the house (calculated) | 12 dB | 7 dB | 4 dB | |

With 16 others: airship 204 calls / 508,000 triangles, Leonardo's ship 192 / 502,000, Iron Wheel 130 / 520,000.

Limits lifted that day: 12 people in a place became 24; introductions of a newcomer to a crowd are no longer cut off
(800 messages in a burst); whoever arrives stands on a free spot; silent people send almost nothing (Opus DTX, checked
against whispers: none of it lost); above eight others, a voice goes to the nearest eight, and those who spoke in the last few seconds
come before the silent ones (`among` in `voice.js`).

Maps: standard 75 provinces, Machiavelli 81, Modern (10 players) 141, Youngstown (10) 180, World (17) 203. On a table of the
same size a province of World is about 60% as wide as one of standard.

Not built: a voice relay (each person sends one stream instead of sixteen), a larger hall with a larger table and more small rooms.
