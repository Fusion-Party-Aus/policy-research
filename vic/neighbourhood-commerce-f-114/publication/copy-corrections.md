# Text corrections for editorial approval

Correct the three live publications together. The text uses their existing fields and can be published separately from the figure work.

All four public URLs returned HTTP 200 when inspected on 28 November 2026. The research page and both articles carried figures that predated the earlier inventory corrections. The Complete Neighbourhoods programme page carried a resident account and an advocacy history, with no superseded model percentage found in its main copy.

| Publication | Amend |
| --- | --- |
| Research, `79d48571-5811-4f53-b5c7-ce16f777bd82` | Abstract, key findings, numerical body paragraphs, inventory and population methods, route limits and correction notice. |
| Analysis, `d6bb2ae3-2308-4c2a-946d-4bcbf60dbee5` | Excerpt, 19% comparison, classification sensitivity, planning wording and correction notice. |
| Strathtulloh case study, `3edea12c-dc25-4c62-8581-800896c144bd` | Excerpt and both thresholds. Retain the statement that another screened node gave a greater 400-metre gain. |
| Complete Neighbourhoods programme | No model number requires replacement. Connect readers to the corrected research if updating the programme links. |

Use the [exact text correction package](text-correction-package.json). It records the published document revisions, each before and after text value, the Portable Text keys, and the place to insert the dated notice. Preserve unchanged links, image credits, tags and publication metadata. Add or update the revision date only upon publication. The full [correction notice](correction-notice.md) can also be used as the linked history for the three shorter on-page notices.

1. Compare the current revisions with the package. Check each targeted block and array before editing. If a document revision changed, reconcile the new text before applying.
2. Apply the approved amendments and retain the original snapshot for the correction history. Where a targeted paragraph carries links or emphasis, preserve them unless they are explicitly corrected.
3. Re-fetch the pages after publication. Check the abstract or excerpt, finding cards, article and research body, incidental mentions of the old figures and the dated material correction. Keep the original values visible in the notice.
