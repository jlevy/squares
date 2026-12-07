# Third-party notices

This repository builds on, copies parts of and is derived from the work below. The notices are those that the
licence of that work requires.

## packing-26-unit-squares

Source: https://github.com/MichaelLLi/packing-26-unit-squares, commit 62c2534d67872d16757482f12a92a4a87c42ed75.
Author: Michael Lingzhi Li. Licence: MIT, reproduced in full below.

What of it is here or derived from it:

* the method (marks, ownership, certificates), the certificate format, the engine (`engine.cpp`, `sqlib.py`) and the
  checker `e1check.cpp`, which the scripts of this repository use and the patch `s27_opposite.patch` modifies;
  these files are not copied into this repository, except as described next;
* the ten Lean source files of the checker `SqCheck` (`lean_checker/README.md` lists their SHA-256 digests), which
  `lean_checker/build_sqcheck.sh` copies from a checkout of the repository and builds unchanged;
* `lean27/Sq27/Core.lean`, derived from `Sq26Lean/Class/SideGE.lean`;
* `lean27/Sq27/Proj.lean`, which contains a copy of `Sq26.Tree.runT_sound` (`Sq26Lean/Tree/Sound.lean`) as
  `proj_runT_sound`;
* the checkers `CPCheck`, `Sq26.checkCertFast_sound` and the tree machinery (`treeRunFastG`, `tf_runG`,
  `treeNeeds_tileFam`), which `lean27/` imports and does not copy.

```
MIT License

Copyright (c) 2026 Michael Lingzhi Li

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
