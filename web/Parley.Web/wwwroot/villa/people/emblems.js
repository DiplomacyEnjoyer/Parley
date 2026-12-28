// One sign for each power on the boards that have signs (boards.js), so that nobody has to rely on colour alone.
// Drawn in a 100 x 100 box; `ink` is the colour of the sign on its own disc. `turkey` is the rules' word for the Turks.
export const EMBLEMS = {
  venice: { color: '#ffdb2e', ink: '#2b1a12', flag: ['checks', '#1d1216'], is: 'mask', path: 'M8 36C22 27 38 29 50 37C62 29 78 27 92 36C93 56 82 70 68 69C59 68 55 60 50 53C45 60 41 68 32 69C18 70 7 56 8 36ZM21 47C26 40 36 41 41 50C35 57 25 56 21 47ZM79 47C74 40 64 41 59 50C65 57 75 56 79 47Z' },
  milan: { color: '#5a9c0a', ink: '#ffffff', flag: ['band', '#ffffff'], is: 'sword', path: 'M50 5L58 17V60H76V69H58V82A9 9 0 1 1 42 82V69H24V60H42V17Z' },
  florence: { color: '#9e0f0f', ink: '#ffffff', flag: ['cross', '#ffffff'], is: 'money bag', path: 'M36 10L44 16L50 9L56 16L64 10L59 26H41ZM40 31H60C78 43 88 60 84 76C81 88 68 91 50 91C32 91 19 88 16 76C12 60 22 43 40 31ZM50 48A14 14 0 1 0 50 76A14 14 0 1 0 50 48Z' },
  papacy: { color: '#fbf8ee', ink: '#2b1a12', flag: ['plain', '#c8a24a'], is: 'key', path: 'M50 3A24 24 0 0 1 57 50V54H76V67H57V73H72V86H57V96H43V50A24 24 0 0 1 50 3ZM50 15A12 12 0 1 0 50 39A12 12 0 1 0 50 15Z' },
  naples: { color: '#4a0d66', ink: '#ffffff', flag: ['bars', '#f6c945'], is: 'open book', path: 'M6 24C22 17 37 19 47 28V82C37 74 22 72 6 77ZM94 24C78 17 63 19 53 28V82C63 74 78 72 94 77Z' },
  france: { color: '#3d84f7', ink: '#ffffff', flag: ['diamond', '#ffffff'], is: 'lily', path: 'M50 5C60 18 64 28 60 42C58 49 56 53 56 58H61C60 48 64 34 77 32C89 31 95 42 91 52C88 59 80 60 77 55C80 50 76 46 72 50C68 54 68 58 69 58H73V67H59C60 76 64 82 70 88H56L50 95L44 88H30C36 82 40 76 41 67H27V58H31C32 58 32 54 28 50C24 46 20 50 23 55C20 60 12 59 9 52C5 42 11 31 23 32C36 34 40 48 39 58H44C44 53 42 49 40 42C36 28 40 18 50 5Z' },
  austria: { color: '#171a1a', ink: '#ffffff', flag: ['saltire', '#ffffff'], is: 'crown', path: 'M8 30L29 47L50 16L71 47L92 30L83 71H17ZM17 76H83V86H17Z' },
  // Ancient Mediterranean: a legion's shield, the sign of Tanit, a temple, a pyramid in the sun, a rising sun
  rome: { color: '#90000c', ink: '#ffffff', flag: ['cross', '#ffffff'], is: 'shield', path: 'M22 8H78V92H22ZM31 17V41L42 46A9 9 0 0 1 58 46L69 41V17H54V35H46V17ZM31 83H46V65H54V83H69V59L58 54A9 9 0 0 1 42 54L31 59Z' },
  carthage: { color: '#5922b1', ink: '#ffffff', flag: ['disc', '#ffffff'], is: 'sign of Tanit', path: 'M50 6A15 15 0 1 1 49.9 6ZM12 41H88V50H57L82 92H18L43 50H12Z' },
  greece: { color: '#54d4ff', ink: '#141a2b', flag: ['bars', '#141a2b'], is: 'temple', path: 'M50 8L93 34V42H7V34ZM14 47H26V78H14ZM34 47H46V78H34ZM54 47H66V78H54ZM74 47H86V78H74ZM8 82H92V92H8Z' },
  egypt: { color: '#e6b42c', ink: '#2b1a12', flag: ['wedge', '#2b1a12'], is: 'pyramid', path: 'M42 28L92 88H-2ZM74 10A13 13 0 1 1 73.9 10Z' },
  persia: { color: '#2e9171', ink: '#ffffff', flag: ['diamond', '#ffffff'], is: 'rising sun', path: 'M20 68A30 30 0 0 1 80 68ZM6 74H94V84H6ZM46 8H54V30H46ZM14 25L20 19L35 34L29 40ZM86 25L80 19L65 34L71 40ZM0 52L2 44L17 48L15 56ZM100 52L98 44L83 48L85 56Z' },
  // Fall of the American Empire
  'british-columbia': { color: '#1100ee', ink: '#ffffff', flag: ['bars', '#ffffff'], is: 'fir tree', path: 'M50 4L74 36H62L82 62H68L90 86H57V97H43V86H10L32 62H18L38 36H26Z' },
  'california': { color: '#ffee00', ink: '#2b1a12', flag: ['wedge', '#2b1a12'], is: 'setting sun', path: 'M18 54A32 32 0 0 1 82 54ZM6 62H94V72H6ZM20 80H80V90H20Z' },
  'florida': { color: '#eeaa77', ink: '#2b1a12', flag: ['checks', '#2b1a12'], is: 'palm tree', path: 'M45 97C50 80 50 62 47 46L55 44C60 62 60 80 58 97ZM50 46C38 28 20 28 6 48C22 42 36 44 50 46ZM50 46C62 28 80 28 94 48C78 42 64 44 50 46ZM50 42C48 22 34 8 14 10C30 18 40 28 50 42ZM50 42C52 22 66 8 86 10C70 18 60 28 50 42Z' },
  'heartland': { color: '#bb7700', ink: '#ffffff', flag: ['post', '#ffffff'], is: 'ear of wheat', path: 'M47 36H53V97H47ZM50 4C58 14 58 24 50 34C42 24 42 14 50 4ZM56 44C58 32 66 26 78 26C78 38 70 44 56 44ZM44 44C42 32 34 26 22 26C22 38 30 44 44 44ZM56 64C58 52 66 46 78 46C78 58 70 64 56 64ZM44 64C42 52 34 46 22 46C22 58 30 64 44 64ZM56 84C58 72 66 66 78 66C78 78 70 84 56 84ZM44 84C42 72 34 66 22 66C22 78 30 84 44 84Z' },
  'new-york': { color: '#442288', ink: '#ffffff', flag: ['cross', '#ffffff'], is: 'skyscraper', path: 'M48 3H52V18H60V30H68V46H76V95H56V80H44V95H24V46H32V30H40V18H48Z' },
  'peru': { color: '#776688', ink: '#ffffff', flag: ['diamond', '#ffffff'], is: 'mountains', path: 'M3 86L36 20L55 56L66 38L97 86ZM36 36L26 56L36 50L45 56Z' },
  'quebec': { color: '#7799ff', ink: '#141a2b', flag: ['saltire', '#141a2b'], is: 'lily', path: 'M50 5C60 18 64 28 60 42C58 49 56 53 56 58H61C60 48 64 34 77 32C89 31 95 42 91 52C88 59 80 60 77 55C80 50 76 46 72 50C68 54 68 58 69 58H73V67H59C60 76 64 82 70 88H56L50 95L44 88H30C36 82 40 76 41 67H27V58H31C32 58 32 54 28 50C24 46 20 50 23 55C20 60 12 59 9 52C5 42 11 31 23 32C36 34 40 48 39 58H44C44 53 42 49 40 42C36 28 40 18 50 5Z' },
  'texas': { color: '#773300', ink: '#ffffff', flag: ['disc', '#ffffff'], is: 'star', path: 'M50 5L61 37L95 37L68 58L78 90L50 70L22 90L32 58L5 37L39 37Z' },
  'cuba': { color: '#88ddff', ink: '#141a2b', flag: ['band', '#141a2b'], is: 'anchor', path: 'M50 4A12 12 0 0 1 56 26V34H72V44H56V80C68 78 76 70 78 60L70 64L80 44L94 62L86 61C84 80 70 92 50 96C30 92 16 80 14 61L6 62L20 44L30 64L22 60C24 70 32 78 44 80V44H28V34H44V26A12 12 0 0 1 50 4ZM50 11A5 5 0 1 0 50 21A5 5 0 1 0 50 11Z' },
  'mexico': { color: '#330000', ink: '#ffffff', flag: ['half', '#ffffff'], is: 'cactus', path: 'M42 96V70H30C20 70 14 62 14 52V36H26V52C26 56 28 58 32 58H42V16A8 8 0 0 1 58 16V48H68C72 48 74 46 74 42V28H86V42C86 52 80 60 70 60H58V96Z' },
  turkey: { color: '#10bcc9', ink: '#2b1a12', flag: ['crescent', '#1d1216'], is: 'crescent', path: 'M66 12A40 40 0 1 0 66 88A33 33 0 1 1 66 12Z' }
};
EMBLEMS.turks = EMBLEMS.turkey;

/** The sign on a disc in the power's colour, with a light and a dark ring so that it shows on any background. `r`: outer radius. */
export function drawEmblem(c, power, x, y, r) {
  const e = EMBLEMS[power]; if (!e) return false;
  const disc = (k, col) => { c.fillStyle = col; c.beginPath(); c.arc(x, y, r * k, 0, 7); c.fill(); };
  disc(1, '#1d1216'); disc(.95, '#fbf1e2'); disc(.87, e.color);
  c.save(); c.translate(x, y); c.scale(r * .0118, r * .0118); c.translate(-50, -50); c.fillStyle = e.ink; c.fill(new Path2D(e.path), 'evenodd'); c.restore(); return true;
}

/* The bold figure on each power's flag, the same as on its pieces on the big table (Core.FLAGS in mockups/worlds/board.js): outlines in a square from 0 to 1, y up. */
export const FIGURES = {
  plain: [], cross: [[[.37, 0], [.63, 0], [.63, 1], [.37, 1]], [[0, .37], [.37, .37], [.37, .63], [0, .63]], [[.63, .37], [1, .37], [1, .63], [.63, .63]]],
  bars: [[[0, .12], [1, .12], [1, .37], [0, .37]], [[0, .63], [1, .63], [1, .88], [0, .88]]], post: [[[.34, 0], [.66, 0], [.66, 1], [.34, 1]]], half: [[[0, 0], [1, 0], [1, .5], [0, .5]]],
  band: [[[0, 0], [.34, 0], [1, .66], [1, 1], [.66, 1], [0, .34]]], checks: [[[0, .5], [.5, .5], [.5, 1], [0, 1]], [[.5, 0], [1, 0], [1, .5], [.5, .5]]], diamond: [[[.5, .06], [.94, .5], [.5, .94], [.06, .5]]],
  saltire: [[[0, 0], [.24, 0], [.5, .26], [.76, 0], [1, 0], [1, .24], [.74, .5], [1, .76], [1, 1], [.76, 1], [.5, .74], [.24, 1], [0, 1], [0, .76], [.26, .5], [0, .24]]],
  crescent: [[[.66, .10], [.46, .07], [.26, .16], [.12, .34], [.10, .56], [.20, .76], [.38, .90], [.58, .93], [.72, .88], [.54, .80], [.43, .66], [.39, .48], [.45, .29], [.55, .17]]],
  wedge: [[[0, 0], [.62, .5], [0, 1]]], disc: [Array.from({ length: 16 }, (_, i) => [.5 + .36 * Math.cos(i * Math.PI / 8), .5 + .36 * Math.sin(i * Math.PI / 8)])] };

/** Paints a power's flag into the path that is clipped now, over the square x, y, w, h. */
export function drawFigure(c, [figure, ink], x, y, w, h = w) {
  c.fillStyle = ink; for (const p of FIGURES[figure]) { c.beginPath(); p.forEach(([a, b], i) => i ? c.lineTo(x + a * w, y + (1 - b) * h) : c.moveTo(x + a * w, y + (1 - b) * h)); c.closePath(); c.fill(); }
}
