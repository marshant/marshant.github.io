# Gaps left by the archive

These files were referenced by the old site but the Wayback Machine never captured them.
If you have copies (old laptop, phone photos, email attachments), drop them into
`src/wp-content/uploads/` at the same path, then edit the post to replace the
*[Image not archived: …]* line with the image, e.g. `![Denim Monster Dice Pouch](/wp-content/uploads/2009/09/dice_monster.JPG)`.
(Don't re-run `scripts/extract.py` once you've started editing, as it overwrites the posts.)

## Post images and downloads

| Missing file | Used on |
|---|---|
| `/wp-content/uploads/2009/09/dice_monster.JPG` | /2009/08/sewing/ |
| `/wp-content/uploads/2009/10/LaTeX_CompSoc.zip` | /portfolio/presentations/ |
| `/wp-content/uploads/2009/10/nieceOnGir_remix.jpg` | /2009/10/a-bit-o-drawing/ |
| `/wp-content/uploads/2009/12/nicolson_at_night.JPG` | /2009/12/tis-the-season/ |
| `/wp-content/uploads/2010/01/techwriting_wnpresentation.pdf` | /2013/09/documentation-for-dev/ |
| `/wp-content/uploads/2010/02/runningamber_reduced.jpg` | /2010/02/running_amber/ |
| `/wp-content/uploads/2012/02/scotwed-194x300.png` | /2012/02/inkscape-and-scalable-vector-graphics/ |
| `/wp-content/uploads/2012/02/scotwed_dress_handles.png` | /2012/02/inkscape-and-scalable-vector-graphics/ |
| `/wp-content/uploads/2012/02/scotwed_sketch.png` | /2012/02/inkscape-and-scalable-vector-graphics/ |

Note: the Documentation for Developers post links to `techwriting_wnpresentation.pdf`, which is missing,
but `/wp-content/uploads/2010/01/techwriting_presentation.pdf` survived and may be the same talk.

## Logos on the Work and Education pages

All the employer/institution logos from 2023 are missing. The pages read fine without them
(the text now takes the full width). To bring them back, add the image inside each
`wp-block-media-text` block in `src/pages/portfolio-curriculum-vitae.md` and `src/pages/education.md`.

| Missing file | Used on |
|---|---|
| `/wp-content/uploads/2023/02/3di-logo-horz-960x192-1.png` | /portfolio/curriculum-vitae/ |
| `/wp-content/uploads/2023/02/NCR-Logo-2048x583-1-1024x292.png` | /portfolio/curriculum-vitae/ |
| `/wp-content/uploads/2023/02/TRCC.png` | /education/ |
| `/wp-content/uploads/2023/02/The_Scout_Association_logo_2018.svg_.png` | /education/ |
| `/wp-content/uploads/2023/02/autonomy-logo.jpg` | /portfolio/curriculum-vitae/ |
| `/wp-content/uploads/2023/02/avaloq-min-2.png` | /education/ |
| `/wp-content/uploads/2023/02/avaloq-min.png` | /portfolio/curriculum-vitae/ |
| `/wp-content/uploads/2023/02/beitbros.jpg` | /portfolio/curriculum-vitae/ |
| `/wp-content/uploads/2023/02/herbs-685x1024.jpg` | /portfolio/curriculum-vitae/ |
| `/wp-content/uploads/2023/02/podfather.jpg` | /portfolio/curriculum-vitae/ |
| `/wp-content/uploads/2023/02/redcross.png` | /education/ |
| `/wp-content/uploads/2023/02/rzss-edinburgh-zoo.png` | /portfolio/curriculum-vitae/ |
| `/wp-content/uploads/2023/02/uoe-1.png` | /education/ |
| `/wp-content/uploads/2023/02/uoe.png` | /portfolio/curriculum-vitae/ |

## Other decisions made during the rebuild

- **Untitled post**: `/2019/05/803/` had no title in WordPress. It has been given its first line,
  "Let me talk to you about entitlement", and is flagged `titleAddedOnRebuild: true` in its front matter.
- **Vimeo embed removed** from the Presentations page: the Tech Meetup recording is no longer on Vimeo
  (as the July 2023 post says). The text link and the PDF slides remain.
- **Old 2009-era pages** (`/gallery/`, the old `/curriculum-vitae/`, the `/publicit/` duplicate) were
  not carried over; they redirect to the blog, the Work page and the Publicity page respectively.
- **Comments** are shown read-only as "archived comments" (20 across 10 posts). Pingbacks were dropped.
- **Author pages** (`/author/dnwood/`) and monthly archives redirect to `/blog/`.
