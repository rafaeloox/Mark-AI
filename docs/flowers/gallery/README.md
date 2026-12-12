# Lotus motion review

Serve this directory with `python -m http.server 3000 --bind 127.0.0.1` and open the loopback root. The static gallery uses local files only. Its controls simulate presentation states. The SVG is a temporary mechanical rig awaiting the owner's original artwork and guide.

| Candidate | Interaction and authorship | Small-size review and runtime |
|---|---|---|
| SVG + CSS / Web Animations | DOM groups accept direct poses. CSS handles this timeline. Web Animations offers explicit seeking if needed later. Designers can export named groups and review timing in the browser. | Browser-native vector rendering. Fine strokes need optical review. No player download. |
| Rive | Editor-authored rigs and state machines support blended reactions. Handoff requires the editable project, exported asset and input bindings. | Vector detail still needs optical review. The web renderer adds a JS/Wasm runtime. Strong candidate if the approved rig needs continuous blending. |
| Lottie | Author a timeline in After Effects and export with Bodymovin. A controller can play named segments and manage interrupted transitions. | SVG rendering preserves vector outlines for supported effects. Conversion and layer count affect fidelity and player cost. Suits a supplied linear animation. |

Selected native SVG for six discrete preview states. The gallery loads local HTML, CSS, JavaScript, a manifest and one integrity-pinned SVG. Other players were assessed architecturally. Frame time, memory and comparative energy remain unmeasured.

## Art handoff

Keep the canonical ID `lotus` in manifest.json. Supply an editable master and a self-contained, trusted SVG with a 160 × 160 viewBox, no scripts, external resources or embedded fonts. Preserve body, crown and face groups with the manifest's pivot coordinates in viewBox units. The face currently exposes a mouth path for the error expression. Review silhouette and facial legibility at 32, 48 and 160 CSS pixels after the original arrives.

The controller loads the manifest, mounts the artwork and maps each state key to a data-state attribute. Keep keys stable. Every control can interrupt any pose. Repeated activations restart the pose. Rest breathes on a 3 s alternate ease-in-out cycle. Thinking holds a tilted pose. Execution sways on a 650 ms alternate ease-in-out cycle. Completion rises over 380 ms ease-out and rests after 1400 ms. Interaction nods over 450 ms ease-out and rests after 850 ms. Error holds until another selection. Reduced motion preserves static pose, text and settle deadlines.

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
a replacement vector. Final artwork awaits the revised design handoff.
Run the pure reducer checks with `node docs/flowers/gallery/check_machine.mjs`.
