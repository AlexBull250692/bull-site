# bull.film

Alex Bull's portfolio. Plain static site: no Webflow, no framework, no dependencies.

## Changing things

| To change… | Edit… |
|---|---|
| A project (title, intro, role, video, credits), add/remove/reorder projects | `projects.json` |
| Bio, client/studio lists, email, phone, socials, showreel, copyright year | `site.json` |
| Look and layout | `assets/css/site.css` |
| Menu, hover previews, showreel lightbox | `assets/js/site.js` |
| Page structure | the templates in `build.py` |

Then run `python3 build.py`. It regenerates `index.html`, `404.html`, `sitemap.xml` and every
`project/<slug>/index.html`. Commit and push the generated files along with the edit.

### Adding a project

1. Put a 16:9 thumbnail (about 1440px wide, JPG) in `assets/img/projects/`.
2. Add an entry to `projects.json`. Its position in the list is its position on the homepage.
   - `hover_vimeo`: Vimeo ID of the short silent loop that plays on hover.
   - `video`: `{"type": "youtube" | "vimeo", "id": "...", "start": 70, "ratio": 56.25}`
     (`ratio` is height ÷ width as a percentage; 100 for square). Use `null` for no video.
   - `credits`: one line each. `**bold**` and `[text](https://link)` are supported; `""` leaves a gap.
3. `python3 build.py`

## Assets

`tools/assets.tsv` lists every image and font the site uses and the Webflow URL it originally came from.
