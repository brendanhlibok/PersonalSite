# brendanhlibok.com

Plain HTML, CSS and JavaScript. No build step: edit a file, refresh the browser.

| File | What it is |
|---|---|
| `index.html` | Home page |
| `hapticbelt.html`, `wrist.html` | Project pages |
| `styles.css` | All styling; colors, width and font are at the top |
| `main.js` | Click-to-play YouTube videos |
| `download_images.py` | Run once to save the photos into `images/` |
| `CNAME` | Custom domain for GitHub Pages |

## First-time setup

1. Run `python download_images.py`. Until then, photos load from Framer's servers.
2. Push everything, including `images/` and `CNAME`, to a public GitHub repo.
3. In the repo: Settings > Pages > Deploy from a branch > `main` / root.
4. Set the custom domain to `brendanhlibok.com`, then update DNS at Squarespace.

Videos play in the page once it is hosted. Opened from disk, they open on YouTube.
