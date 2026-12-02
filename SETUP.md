# Install your GitHub profile README

1. Create a **public** repository named exactly `plabonbanikml` under the account `plabonbanikml` (skip if it already exists). A profile README only appears when the repository name matches the account and the README.md is in the root of its default branch.
2. Extract the ZIP. Copy its contents into the local profile repository, including the hidden `.github` directory. Do not upload the enclosing folder itself. If you have existing profile files, back them up and merge as needed.
3. In PowerShell at the repository root, run:

   ```powershell
   git add README.md SETUP.md assets scripts .github docs
   git commit -m "Add custom ASCII profile README"
   git push
   ```

4. On GitHub, open the repository's **Actions** tab. Enable workflows if requested. Choose **Update profile statistics**, click **Run workflow** and select the default branch. The workflow also runs daily and when its source files change on a push.
5. If the workflow cannot push, check **Settings → Actions → General → Workflow permissions**, repository rules and branch protection. The workflow requires `contents: write` and uses GitHub's built-in token. Do not paste a token into the source code.
6. Open https://github.com/plabonbanikml to see the profile.

## Customize

- `scripts/update_profile.py` contains all profile labels, text, colors and layout. Edit the fields and install dependencies with `python -m pip install Pillow CairoSVG` (Cairo system library may also be needed), then run `python scripts/update_profile.py` to rebuild the SVG and GIF locally without contacting GitHub.
- `assets/portrait.txt` is genuine ASCII art converted from your uploaded photo, with background manually masked; the original photograph is not included in this package.
- `assets/profile.gif` is the animated card displayed in the README. It reveals the portrait from top to bottom, holds it, and repeats. `assets/profile.svg` is the static vector version.
- `assets/stats.json` stores the most recently retrieved stats. A dash indicates data has not yet been fetched or is unavailable. Contributions use GitHub's default past-year contribution calendar and may omit private activity. Stars exclude forks; repositories and followers are public account counts.
- No email or LinkedIn address has been invented or included. Verify your name, skills and repository URLs before publishing; adjust them in the renderer or README if necessary.
- The renderer was tested offline; live GitHub API requests and the Actions run must be verified after installation. Scheduled workflows on public repositories can be disabled by GitHub after inactivity.

## Enable Chess Arena

1. Push the updated files including `docs/`.
2. In the profile repository, open **Settings → Pages**. Under Build and deployment choose **Deploy from a branch**, select your default branch (normally `main`) and `/docs`, then **Save**.
3. After Pages reports a successful deployment, open `https://plabonbanikml.github.io/plabonbanikml/`. The chess card in your README links here. If using a custom domain or different repository name, update both links in README.md.
4. To test locally, run `python -m http.server 8000 --directory docs` from the repository root and open `http://localhost:8000`. Internet is required to load the pinned chess.js 1.4.0 module from jsDelivr. No API key or backend is needed.

The only mode is Hard (human plays White against the computer). The contribution-grid-inspired board uses rounded muted-teal and navy squares matching the animated profile; colors are decorative, not actual contribution data. The custom engine uses time-limited iterative deepening, alpha-beta pruning and capture extensions in a Web Worker. It is not Stockfish and its playing strength is not rated. The game itself is hosted on Pages rather than embedded in the README, which cannot run JavaScript. The chess.js CDN dependency requires internet access.
