// Lets the drawings run in Node: canvas, paths and the fonts of the channel. In a browser nothing of this is needed.
import * as N from '@napi-rs/canvas';
import { fileURLToPath } from 'node:url';
globalThis.Path2D = N.Path2D; globalThis.DOMMatrix = N.DOMMatrix;
const F = fileURLToPath(new URL('../../assets/fonts/', import.meta.url));
N.GlobalFonts.registerFromPath(F + 'Anton-Regular.ttf', 'Anton'); N.GlobalFonts.registerFromPath(F + 'BarlowCondensed-Bold.ttf', 'Barlow');
export const createCanvas = N.createCanvas;
