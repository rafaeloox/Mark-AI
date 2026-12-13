# Numbered Flowers review

## Motion delivery · December 13, 2026

`motion.mjs` animates the existing 24 vector adaptations without changing their
paths, fills or ordering. The newly supplied collection sheet and individual
WEBPs match the numbered character references. The supplied LEIA-ME confirms
that names and animations were not defined in the artwork package. These motion
choices are a new review proposal, not a claim of previously approved animation.

Each character has a profile for its articulated parts, plus breathing, blinking,
thinking, execution, completion, greeting and error reactions. Pointer tracking
is bounded to 3 × 2 SVG units. Keyboard activation and touch use the existing
event controls. Pause persists across state changes; reduced motion disables
scripted motion while retaining the original static state poses. Offscreen and
hidden-tab animation is paused. The six small size samples remain pose samples;
the large character is the full motion preview.

Native SVG + Web Animations was selected over adding Rive: the existing artwork
is already articulated SVG, no runtime or editor dependency is necessary, and
state changes can cancel animations directly. This is reversible by removing
the motion controller import and calls. Rive remains an option if future art
requires mesh deformation. There is no performance or energy saving claim.

Run `node check_motion.mjs` and `node check_machine.mjs` for controller checks.
`node export_motion.mjs /absolute/output` writes 24 transparent SVGs with idle
motion and blinking. Open these directly in a browser or embed with `<img>`;
some image applications display only their first frame. The portable HTML
export contains all 24 characters and all six interactive state controls.

Validation in this session: controller lifecycle checks passed for all 24
profiles; all SVG pins and export XML checked. Browser launch was blocked by
the environment, so the new motion has not received browser visual acceptance.
The full Python suite was attempted: 138 tests, 20 errors, 7 skips; the errors
are socket permission failures in the existing operator tests. No core code
was changed. Safari, touch on a physical phone, and visual acceptance remain
pending. The official logo bytes could not be downloaded in this environment;
the gallery uses a text header and introduces no substitute logo.

## Original rig baseline

The 24 IDs follow the approved collection sheet in row-major order. Flower 01
through Flower 24 are review labels. Each implemented rig uses a 320 × 320
viewBox matching its corresponding transparent PNG in Mark-AI_Flowers_24.zip.
Source images are reference material only. The gallery loads individual SVGs with
versioned SHA-256 integrity pins. All 24 entries have a rig. The light centers of 10 and 17 retain the original white eyes. Posture and the adjacent text label also convey state.

| ID | Articulation under review |
|---|---|
| 01 | The two front pink petals open around their shared base. |
| 02 | The purple side wings lift around the center with staggered starts. |
| 03 | The golden rays turn around the dark disk. |
| 04 | The outer right flap opens 4 degrees in 320 ms, followed by the inner curl. |
| 05 | The pale halo expands around the orange disk. |
| 06 | The violet tip bends and returns in 420 ms, with a delayed upper lobe. |
| 07 | The central orange tip extends as the side lobes close. |
| 08 | Blue lobes lift from left to right in three beats. |
| 09 | Lower petals spread before the upper petal rises. |
| 10 | The ivory opening tips up around the narrow base. |
| 11 | The violet lobes bow above the gold base. |
| 12 | The gold column points right and settles. |
| 13 | The violet star shifts from the left support to the right. |
| 14 | The three orange and yellow rings compress in sequence. |
| 15 | The blue fan lifts both corners around its lower vertex. |
| 16 | The tilted center slides toward the upper right. |
| 17 | The orange arc rises, followed by the ivory cup edges. |
| 18 | The blue lance extends before the green base advances. |
| 19 | The red petals and dark center nod once to the left and return. |
| 20 | The bell swings left and right; the hanging fringe follows. |
| 21 | The lower purple band draws toward the spiral center. |
| 22 | The yellow star expands independently of the cream petals. |
| 23 | The red bloom and coral stripe pivot around the lower tip. |
| 24 | The lower pink petals gather inward and hold for 100 ms. |

The shared event reducer drives all six states. Start activity and Continue
advance the simulated sequence. Cancel, Simulate failure, Retry and Dismiss
exercise interruption and recovery. Activate the character to greet it or use
the separate pose-review disclosure. Reduced motion retains static pose changes.
Compare the labeled 32, 48 and 160 px samples on both backgrounds.

Serve this directory on loopback with Python's http.server. Run
`node check_machine.mjs` and `python check_browser.py` here. Generate the
portable HTML with `python export_html.py /tmp/Flowers-review.html`.
Gestures follow the approved collection movement guide. The vector adaptations await visual review. Earlier character studies remain in Git history.

