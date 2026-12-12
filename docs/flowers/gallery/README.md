# Flowers character review

Serve this directory with `python -m http.server 3000 --bind 127.0.0.1`.
The cast selector supports all 24 working names. A character with awaiting-art
status has no rig or motion controls. The first six vector studies follow the
original 24-character catalog, with the family lineup and biome sheet as secondary
references. The first six studies have also been compared with the individual Batch 01 PNGs,
the light/dark proof and the motion guide. Owner visual review remains pending.

## Character handoff

Each catalog entry has a stable ID, display name and review status. Vector studies
add one self-contained, locally reviewed SVG in rigs/, a SHA-256 integrity pin,
a gesture description and named articulation groups styled in review.css. The body and eyes retain
their state cues across characters. The current rigs share a 160 × 160 viewBox
and body and eyes class hooks. Review movement, silhouette and expression at
32, 48 and 160 CSS pixels on both surfaces. The reference PNGs stay out of the
runtime. Review status must be changed explicitly after owner feedback.

## Controls and export

Start activity, Continue, Cancel, Simulate failure, Retry and Dismiss feed the
shared event reducer. A greeting interrupts active phases. Error waits for retry
or dismissal. Completion and interaction settle after 1400 and 850 ms. Controls
inside Review individual poses are manual overrides. Reduced motion removes
animation and interpolation while retaining the chosen pose and its text label.

Run `node check_machine.mjs` and `python check_browser.py` here. Browser tests
exercise catalog navigation and repeat the six-state suite for every implemented
rig on desktop and touch emulation with reduced motion. Generate a standalone
private HTML with `python export_html.py /tmp/Flowers-review.html`. The exporter
verifies each local SVG digest and embeds the catalog, artwork, styles and controller.

SVG and CSS keep authored groups directly addressable without a player dependency.
Rive offers editor-authored interactivity and blending with an additional runtime.
Lottie offers authored timelines with application code for interrupted segments.
The branch uses native SVG for these discrete poses. Comparative frame time and
energy have not been measured. Reverting this batch restores the prior study.

## Batch 01 quality review

| Character | Rest-pose correction | Execution joint |
|---|---|---|
| Lotus | Mint cup, pale center and low overlapping leaves | Opposed front petals open 4 degrees over 420 ms |
| Orchid | Broader pink-lilac wings, notched lip and gold center | Wings lift 70 ms apart with smaller lip travel |
| Sunflower | Rounded golden rays, peach disk and low green leaves | Crown tilts 5 degrees and extends around the stationary disk |
| Rose | Ruby outer folds cross in front of the pale center | Front flap retracts and opens over 320 ms |
| Magnolia | Peach-ivory tepals surround a raised face over two leaves | Front pair opens slowly and holds |
| Camellia | Rounded coral rings, peach inner collar and round face | Outer ring follows the 3-degree inner tilt after 60 ms |

Batch 02 uses the existing awaiting-art entries for Nymphaea, Victoria, Hydro,
Hibiscus, Begonia and Heliconia. Attach each reviewed SVG and digest independently
when its handoff arrives. The owner decides final visual approval.
