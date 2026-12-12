const stage = document.querySelector('#stage');
const controls = document.querySelector('#controls');
const status = document.querySelector('#status');

async function read(path) {
  const response = await fetch(path);
  if (!response.ok) throw new Error('Asset unavailable');
  return response;
}

async function start() {
  const spec = await (await read('./manifest.json')).json();
  const source = await (await read(spec.asset)).text();
  const svg = new DOMParser().parseFromString(source, 'image/svg+xml').documentElement;
  if (svg.localName !== 'svg') throw new Error('Invalid rig');
  document.querySelector('#rig').append(document.importNode(svg, true));
  let timer;
  function select(state) {
    clearTimeout(timer);
    // Remount the small rig so a repeated activation restarts its CSS timeline.
    const rig = stage.firstElementChild;
    rig.replaceWith(rig.cloneNode(true));
    stage.dataset.state = state;
    for (const button of controls.children) {
      button.setAttribute('aria-pressed', String(button.value === state));
    }
    status.textContent = 'Current state · ' + spec.states[state];
    if (spec.settleMs[state]) timer = setTimeout(() => select(spec.initial), spec.settleMs[state]);
  }
  for (const [state, label] of Object.entries(spec.states)) {
    const button = document.createElement('button');
    button.textContent = label;
    button.value = state;
    button.onclick = () => select(state);
    controls.append(button);
  }
  stage.onclick = () => select('interacting');
  select(spec.initial);
  stage.disabled = false;
}
start().catch(() => { status.textContent = 'Unable to load Lotus. Reload to retry.'; });
