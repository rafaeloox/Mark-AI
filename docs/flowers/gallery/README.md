# Flowers character review

Serve this directory with `python -m http.server 3000 --bind 127.0.0.1`.
The cast selector supports all 24 working names. A character with awaiting-art
status has no rig or motion controls. The first six vector studies follow the
original 24-character catalog, with the family lineup and biome sheet as secondary
references. Final PNG and movement-sheet comparisons remain pending for each.

## Character handoff

Each catalog entry has a stable ID, display name and review status. Vector studies
add one self-contained, locally reviewed SVG in rigs/, a SHA-256 integrity pin,
a gesture description and six fold-group transforms. The body and eyes retain
their state cues across characters. The current rigs share a 160 × 160 viewBox
and body, fold and eyes class hooks. Review movement, silhouette and expression at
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
