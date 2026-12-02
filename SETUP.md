GitHub Pages serves the chess game and its browser assets from `docs/`. The `Deploy GitHub Pages` workflow publishes that folder whenever it changes on `main`. Enable GitHub Actions as the Pages build and deployment source in the repository's Pages settings, then push to `main` or run the workflow manually.

The README chess image links directly to the game at https://plabonbanikml.github.io/plabonbanikml/. Chess rules and the Stockfish engine run locally in the browser; gameplay does not require a login or a third-party chess service. The light and dark board artwork follows the visitor's system theme.

The vendored chess.js dependency is MIT licensed. The Stockfish.js 17.1 lite single-threaded WebAssembly engine is GPL-3.0 licensed; its license and upstream source attribution are included in `docs/stockfish/`.
