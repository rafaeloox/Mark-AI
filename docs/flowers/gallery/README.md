# Lotus motion review

Serve this directory with `python -m http.server 3000 --bind 127.0.0.1` and open the loopback root. The static gallery uses local files only. Its controls simulate presentation states. The provisional SVG follows Lotus-compacto.png and Lotus-poses.png.

| Candidate | Interaction and authorship | Small-size review and runtime |
|---|---|---|
| SVG + CSS / Web Animations | DOM groups accept direct poses. CSS handles this timeline. Web Animations offers explicit seeking if needed later. Designers can export named groups and review timing in the browser. | Browser-native vector rendering. Fine strokes need optical review. No player download. |
| Rive | Editor-authored rigs and state machines support blended reactions. Handoff requires the editable project, exported asset and input bindings. | Vector detail still needs optical review. The web renderer adds a JS/Wasm runtime. Strong candidate if the approved rig needs continuous blending. |
| Lottie | Author a timeline in After Effects and export with Bodymovin. A controller can play named segments and manage interrupted transitions. | SVG rendering preserves vector outlines for supported effects. Conversion and layer count affect fidelity and player cost. Suits a supplied linear animation. |

Selected native SVG for six discrete preview states. The gallery loads local HTML, CSS, JavaScript, a manifest and one integrity-pinned SVG. Other players were assessed architecturally. Frame time, memory and comparative energy remain unmeasured.

## Art handoff

Use the canonical ID `lotus` and the 480 × 480 viewBox. Body, fold and eyes share the pivots recorded in the manifest. The single outer contour stays intact. Rest rocks on a 4 s cycle; thinking raises the eyes before the fold; execution leans forward twice in 1.7 s; completion settles with arched eyes; interaction tilts over 320 ms; error holds a lowered gaze. Reduced motion shows the static poses. Completion and interaction return to rest after 1400 and 850 ms.

The actual-size grid repeats the active state at 32, 48 and 160 CSS pixels on light and dark surfaces. Text contrast is 13.05:1 and 14.48:1 respectively. Generate an offline copy with `python docs/flowers/gallery/export_html.py /tmp/Lotus-review.html`. The exporter checks the same SVG digest before embedding all sources.

Replace the SVG and adapt the pose selectors in review.css together. Supply per-state pose references and approved timing changes for review. Future appearances can provide separate manifests and artwork through the same interface. Approval requires a separate visual review.

## Verification

Run `python docs/flowers/gallery/check_browser.py` from the repository root with Python Playwright and Chromium. It serves loopback on an ephemeral port, exercises all states, interrupts and replays timed reactions, checks reduced motion, and captures desktop and mobile-size screenshots under /tmp. Run the repository suite with `python -m unittest discover -v`. Reverting this branch's commit removes the gallery.

## Event walkthrough

Start activity enters thinking. Continue advances to executing and then complete.
Cancel from either active phase returns to rest. Simulate failure enters error.
Retry resumes thinking and Dismiss returns to rest. Greeting interrupts an active
phase and returns to rest after its timer. Error persists until retry or dismissal.
Repeated greetings restart the timer. Unsupported events leave the clock and pose
untouched. The separate review disclosure lets a reviewer override any pose.

The rig keeps its DOM identity across state changes. Its approved-for-testing byte
digest is pinned in the versioned manifest. Update the digest only after inspecting
a replacement vector. The vector study awaits owner review.
Run the pure reducer checks with `node docs/flowers/gallery/check_machine.mjs`.
