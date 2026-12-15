import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";

const APPLICATION_SOURCE = readFileSync(new URL("../src/application.js", import.meta.url), "utf8");

function functionBody(source: string, name: string): string {
  const start = source.indexOf(`function ${name}(`);
  assert.notEqual(start, -1, `missing function ${name}`);
  const open = source.indexOf("{", start);
  let depth = 0;
  for (let index = open; index < source.length; index++) {
    const ch = source[index];
    if (ch === "{") {
      depth += 1;
    } else if (ch === "}") {
      depth -= 1;
      if (depth === 0) {
        return source.slice(open, index + 1);
      }
    }
  }
  throw new Error(`unterminated function ${name}`);
}

test("application prefers preloaded in-memory corpus with #atlas-data fallback", () => {
  assert.match(APPLICATION_SOURCE, /__SQUARES_CORPUS__/);
  assert.match(
    APPLICATION_SOURCE,
    /const DATA =\s*preloadedCorpus \?\? decodeCorpus\(JSON\.parse\(htmlNode\("atlas-data"\)\.textContent \?\? "null"\)\);/,
  );
});

test("renderTweenScene reuses stage square targets and skips duplicate fill writes", () => {
  const tween = functionBody(APPLICATION_SOURCE, "renderTweenScene");
  assert.doesNotMatch(tween, /new Map\(/);
  assert.doesNotMatch(tween, /Array\.from\(pool/);
  assert.match(tween, /renderStage\(tweenStageTargets,/);
  assert.match(tween, /paintSquares\([\s\S]*?,\s*false,\s*\)/);

  const paint = functionBody(APPLICATION_SOURCE, "paintSquares");
  assert.match(paint, /if \(applyFills\)/);

  const nodeFor = functionBody(APPLICATION_SOURCE, "nodeFor");
  assert.match(nodeFor, /stageSquares\.set\(identity, \{ node: g, shape: rect \}\)/);
});

test("syncStageAccessibility guards per-square DOM attribute writes behind a state signature", () => {
  const sync = functionBody(APPLICATION_SOURCE, "syncStageAccessibility");
  assert.match(sync, /if \(base !== lastAccessibilityBase\)/);
  assert.match(sync, /else if \(interactive && keyboardSquare !== lastKeyboardSquare\)/);
  assert.match(sync, /if \(stageLabel !== lastStageAriaLabel\)/);
});
