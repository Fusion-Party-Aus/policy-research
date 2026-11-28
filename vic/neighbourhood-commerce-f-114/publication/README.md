# Publishing the F-114 corrections

The [text correction package](copy-corrections.md) can be approved independently of the frontend. It is based on a read-only check of the public pages and published Sanity documents. Nothing has been changed in production.

| Package | What to review |
| --- | --- |
| Text correction | Exact before/after text and published revisions in `text-correction-package.json`. |
| Related research fix | `frontend-fix.patch` filters after GROQ dereferencing and checks references before rendering cards or structured data. It is independent of the image feature. |
| Optional inline figures | `frontend-figures.patch`, `Figure.astro` and `figure-blocks.json`. The figure patch follows the reference fix. It adds a research body caption field, retains the blog caption field and keeps methodology and limitations as text. |

The original patch did not apply to the current checkout. The replacement patches target website revision `d678e65753357d9e8c6efe3ff78b44bf2fbd8636`. The active research route reads from `content-service.ts` through the site's content context. The older client in `sanity.ts` is covered as well.

Use figure placements only after approval on a preview. Keep the original hero images and credits. Use the selected charts with readable captions and a text or table equivalent. Supplementary maps and the zoning-derived series should stay with the working paper. The Sanity image renderer responds with several raster widths of the same composition. A dedicated mobile crop or alternate file needs picture-source or schema support before placing wide maps in articles.

Keep the figure rollout and text correction as separate review decisions. The correction table and notices carry the substantive findings without requiring an image.
