# Publication integration — prepared, not applied

> **Do not merge or deploy these changes without human authorisation.** Nothing in this directory has been applied to Sanity, the live website or the `reclaim-website` repository.

## 1. What the deployed site supports

The Sanity project is `qwl3f8jb`, dataset `production`. The relevant document types are `researchResource` and `blogPost`. Both schemas declare a `body` array that accepts:

- `block` (normal, h2–h4, blockquote; strong, em, code, link marks);
- `image` with `alt` and `caption` fields and hotspot;
- `table` (rendered by a custom component).

The Astro pages render the body with `astro-portabletext`:

- `src/pages/research/[slug].astro`
- `src/pages/blog/[slug].astro`

Both pass custom components only for `mark.link` and `type.table`. There is **no custom image component**. The default Portable Text renderer may emit an image, but it does not use the schema's `caption` field and does not provide the responsive `srcset`, figure styling or caption treatment required for research graphics. The blog page also has a separate `renderPortableText` helper that ignores images entirely; that helper is not the one used by the current blog page, but it should be fixed if any other route uses it.

**Conclusion:** inline image *data* is supported by the schema, but publication-quality figure rendering is not. Adding a figure component is a small, contained frontend change. Do not add image blocks to published documents until that component is deployed and tested on a preview.

## 2. Permanent frontend fix

Add `publication/Figure.astro` to `src/components/portable-text/Figure.astro` and pass it as the `image` type in both pages:

```astro
---
// src/pages/blog/[slug].astro and src/pages/research/[slug].astro
import Figure from '../../components/portable-text/Figure.astro'
---
<PortableText
  value={post.body}
  components={{
    mark: { link: CustomLink },
    type: { table: TableBlock, image: Figure },
  }}
/>
```

The component:

- reads `value.asset`, `value.alt` and `value.caption`;
- emits a `<figure>` with a responsive `srcset` at 800, 1200 and 1600 px;
- uses `loading="lazy"` and `decoding="async"`;
- keeps the caption outside the image, in the site's sans face;
- falls back to an empty alt only when the editor has not supplied one (and flags it in the preview);
- does not use `dangerouslySetInnerHTML`.

`publication/frontend-fix.patch` contains the proposed diff. It is a review artefact, not applied.

## 3. The related-research 500 error

The current `main` of `reclaim-website` projects related research with:

```groq
"relatedResearch": relatedResearch[]->[defined(@)]{ ... }
```

That filter is the right fix for an array containing `null`. The deployed 500 occurred because the frontend dereferenced `related.slug.current` on a null entry. Do not remove `[defined(@)]`. As a defence in depth, the page should also filter before mapping:

```ts
const relatedResearch = (resource.relatedResearch || []).filter(Boolean)
```

and use `relatedResearch` in both the structured data and the rendered list. This change is included in the proposed patch. It does not alter the GROQ projection.

## 4. Figure placements

Avoid repeating every figure in every publication. Recommended placement:

| Publication | Figure | Placement | Why |
| --- | --- | --- | --- |
| Research: *The missing corner store* (`79d48571-5811-4f53-b5c7-ce16f777bd82`) | Figure 1 | After the opening finding, before "What the comparison found" | Orients the reader to the eight suburbs and the two cohorts |
| Research | Figure 5 | In "What the comparison found", after the format table | Shows the format contrast at 800 m |
| Research | Figure 3 | In "What the comparison found", after Figure 5 | Shows the full spatial pattern and the network method |
| Research | Figure 4 | In "One hypothetical shop in Strathtulloh" | The principal public-facing intervention graphic |
| Research | Figure 8 | In "Population allocation", after the sensitivity table | Shows why the level moves but the contrast does not |
| Analysis: *Where did the neighbourhood corner shop go?* (`d6bb2ae3-2308-4c2a-946d-4bcbf60dbee5`) | Figure 2 | After the first two paragraphs | The matched-neighbourhood comparison is the article's argument |
| Analysis | Figure 7 | After the comparison paragraph | Shows all eight suburbs and prevents a two-panel cherry-pick reading |
| Case study: *What difference could one grocery shop make in Strathtulloh?* (`3edea12c-dc25-4c62-8581-800896c144bd`) | Figure 4 | After the existing-access paragraph | The two-panel before/after is the case study |
| Case study | Figure 9 | After the 400 m paragraph | A simple summary of the modelled change |
| Programme: *Complete Neighbourhoods* | Figure 1 or Figure 4 | Link to the research rather than embedding all figures | Avoids turning the programme page into a figure gallery |

The research page should not embed Figures 1, 3, 4, 5 and 8 all at full width in sequence. If space is tight, use Figure 1, Figure 5 and Figure 4; link the rest to the repository.

## 5. Copy corrections required before publication

These are **not** applied. The exact before/after strings are in `publication/copy-corrections.md`; the minimum corrections are summarised here.

### Research resource (`79d48571-5811-4f53-b5c7-ce16f777bd82`)

- Key finding 1: replace "18.9% ... mapped standalone convenience shop" with "18.9% ... mapped **distributed grocery shop** (a standalone convenience shop outside mapped commercial land)"; add that standalone convenience including commercial land is 26.1%.
- Key finding 2: replace "42.2% ... 26.0%" with **37.9% ... 23.1%**.
- Key finding 3: replace "18.3% to 46.1% ... 2,427" with **7.9% to 41.1% ... about 2,892**.
- Body: replace the Strathtulloh 18.3%/2.1% figures with **7.9%/0.7%**; replace 46.1%/8.7% with **41.1%/8.2%**; replace 2,427/581 with **2,892/654**.
- Body: replace "The position that maximised 400 m coverage was different" with "The same candidate also maximised 400 m coverage among those tested."
- Body: replace "18.3% ... 78.8% vs 59.4%" with **7.9% ... 67.8% vs 38.2%** if the 2021-Census comparison is retained.
- Methodology: update the grocery count from 109 to **99**; update the supermarket/standalone/petrol/specialist counts to **26/7/26/40** and describe the petrol count as records, not verified sites.
- Limitations: update "28 of 109" to **26 of 99**; update the 5.3% off-network claim to the current **0.6% over 150 m** and **1.2% unresolved** (network or snap), or remove the 5.3% sentence.
- Add a short correction note linking to `corrections.md` and `outputs/correction_log.csv`.

### Analysis (`d6bb2ae3-2308-4c2a-946d-4bcbf60dbee5`)

- "about 19% ... mapped standalone convenience shop" -> "about 19% ... mapped **distributed grocery shop**".
- "Supermarkets were present ... about 17% in Thornhill Park to 45% in Cobblebank" -> keep the range, but state that Strathtulloh is **7.9%**, not 18%.
- Add one sentence: "Standalone convenience access including shops inside commercial centres is 26.1% in the established cohort, so the 19% figure is the distributed subset."
- Do not describe the 0.02% contemporary figure as exactly zero; say "effectively zero (three addresses, via a cross-boundary shop)".

### Case study (`3edea12c-dc25-4c62-8581-800896c144bd`)

- 18.3% -> **7.9%**; 2.1% -> **0.7%**; 46.1% -> **41.1%**; 2,427 -> **2,892**; 8.7% -> **8.2%**; 581 -> **654**.
- "A different location performed best at 400 metres" -> **"The same candidate also performed best at 400 metres among those tested."**
- Keep the caveat that the model assumes a shop exists and is operating; it does not establish a parcel, permit or commercial viability.

### Programme page

- No numerical claims are made there. Add a link to the corrected research page and the figure manifest rather than embedding figures.

## 6. Proposed Sanity content objects

`publication/figure-blocks.json` lists the image blocks to create once the frontend component is live. Each entry has:

- `assetFilename` — the file to upload from `outputs/visualisations/publication/`;
- `alt` — the alternative text;
- `caption` — the visible caption;
- `placement` — a heading or paragraph anchor in the target document.

Upload the PNG or WebP to Sanity, not the SVG. Use the PNG for compatibility; the vector master remains in the repository. Sanity will generate its own responsive derivatives.

## 7. Rollout checklist

1. Merge the frontend figure component behind a preview deployment.
2. Add one image block to a draft document; confirm the image, caption, alt text and mobile layout.
3. Confirm the related-research projection still filters null and the research page returns 200.
4. Apply the copy corrections and image blocks to drafts.
5. Have a human reviewer check the figures at desktop and mobile sizes.
6. Publish only after authorisation. Do not merge the frontend change and the content change in the same unreviewed step.
