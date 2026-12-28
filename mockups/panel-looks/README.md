# Three looks for the order panel (test pictures)

`looks.js` holds the looks: the campaign folder, the ship's instrument and the Vienna portfolio. `sheet.js` lays the order sheet out like `handmap.js`
does, `turn.js` is a 17 against 17 turn, `paint.js` paints everything. Serve the repository's root over http and open `mockups/panel-looks/flat.html`;
`flat('folder', 'LAST')` or `flat('vienna', 'CHOOSE')` in the console returns a canvas. The map itself is `flatmap.js` with its `style` option.
The owner picked the campaign folder (2026-12-28); the game paints it with `web/Parley.Web/wwwroot/villa/folder.js`, and nothing here is used by the game. Fonts (all SIL Open Font License 1.1): Libre Caslon Text and Condensed, Alegreya, Federo, Josefin Sans, Oswald.
They come from the Fontsource packages on npm; only those of the chosen look go into the game, with their licence texts.
