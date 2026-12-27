// Run with a trusted, locally built MakeMyClip module. No downloads or project writes.
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';

if (!process.argv[2]) throw new Error('Pass the path to the compiled timeline/transcript.js module.');
const {findRetakes} = await import(pathToFileURL(resolve(process.argv[2])).href);
const cases = JSON.parse(readFileSync(new URL('./fixtures/retake-pairs.json', import.meta.url), 'utf8'));
const proposals = {};
for (const test of cases) {
  const words = [];
  for (const [line, start] of [[test.first, 0], [test.second, 2.2 + (test.gap ?? 0.6)]]) {
    const tokens = line.split(/\s+/);
    const length = 2.2 / tokens.length;
    tokens.forEach((text, i) => words.push({
      index: words.length, text, startSec: start + i * length, endSec: start + (i + 1) * length,
    }));
  }
  const last = test.first.split(/\s+/).length - 1;
  proposals[test.case] = findRetakes(words).some(r => r.fromIndex === 0 && r.toIndex === last);
}
console.log(JSON.stringify(proposals, null, 2));
