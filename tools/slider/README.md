# Slider tools (drawing laid over the old-label photo)

Kept off the public site (`_redirects`: /tools/*). Scripts written in the 29 Nov session; paths inside them point at
that session's scratchpad (`V=...scratchpad/vec/`) - set V to this folder (or wherever drawT/ and over4/ live) first.

- `drawT/<job>.png`: the job's drawing with a transparent background (Flexi file -> Label Vectors SVG -> rendered),
  cut line (CutContour, magenta) included. `<job>-white.png`: same on white where no transparent copy was kept.
- `ov4.py <jobs>`: automatic fit (SIFT + homography, flat scans = move/turn/resize only), writes over4/<job>.png at 2x
  the photo's size; dicts at the top: BASE (photo to fit on), MAT (material: silver default, gold, white, yellow,
  cream), FLAT, NOFLAT, FORCEH (hand matrices), HOLEJOBS, HULLFILL, CLEARFILM, CUTOK.
- `pointfit.py JOB PHOTO MAT "dx,dy>px,py;..."`: by hand, 3 point pairs (affine) or 4 (perspective).
- `cornerfit.py JOB PHOTO x0 y0 x1 y1 x2 y2 x3 y3 [white]`: the drawing's ink box to 4 photo corners.
- `flatfit.py`: fine-tune move/turn/size on edges.
- `final.json`: which design file and pieces each job's drawing came from. `jobs.json`: id, title, photos.
- `cands.txt`: the photo + crop used per job in the last batch.

Rules from the owner: only what is inside the cut line shows, the cut line itself is not drawn; inside the label is
solid in the material color (white ink on silver/gold = bare material); holes stay open; flat scans get no
distortion; lasered plates are reversed (black in the file = bare metal); a photo with several labels is split, one
slider each (`overlays` in data.js); a slider on the new print sets `overlayOn` (marked "Printed").
Publishing: save over4 as images/work/<job>-overlayNN.webp (a new NN each time so browsers fetch it), set
`overlay` in assets/js/data.js, raise ?v= on every page's asset links, push main (Cloudflare Pages deploys).

## 30 Nov session additions
Scripts now find their own folder (V= is tools/slider). New helpers: `grid.py` (labelled grid to read points),
`sheet.py JOB` (all photos + drawing side by side), `blend.py` (55% blend check), `multitag.py` (many small tags in one
photo, each piece to 4 corners), `clipdark.py` (clip an overlay to its dark border), `publish.py NN job:photo[:old]`.
pointfit.py options (environment variables): REFINE=1|affine (edge fine-tune), TPS=1 (bend through all points),
FLOW=n (fine-tune a bent label onto the photo's lines), CLEAR/BARE (boxes left open / bare), PINKLOOSE, ARCHOLES,
CUTWHITE, KEEPWHITE, BARECOLOR, INKONLY (stencil: only ink shows), ALPHAMASK, ERODE. Every fit used: fits.txt.
Not done: p028, p131, p059, p138, p049 second badge (drawing differs from the photos), p034 (needs full-size drawing),
p002 (kept as before/after).
Three layers in one picture: an `overlays` entry with `print3` (the print photo warped into the old photo's frame and cut to
the label, 2x size, made by print2old.py or by matching the two overlays) gives one slider with two handles: old | drawing | print.

Owner, 30 Nov: "rotation is fine, avoid distorting unless it is really off" and "rather it look good than perfectly aligned": place with move/turn/size only (simfit.py), no bending; tilt only for photos really taken at an angle.
