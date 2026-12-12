import { reduce } from './machine.mjs';

const stage = document.querySelector('#stage');
const controls = document.querySelector('#controls');
const events = document.querySelector('#events');
const status = document.querySelector('#status');
const labels = { start:'Start activity', advance:'Continue', interrupt:'Cancel', fail:'Simulate failure',
  retry:'Retry', dismiss:'Dismiss' };

async function read(path, options) {
  const response = await fetch(path, options);
  if (!response.ok) throw new Error('Asset unavailable');
  return response;
}

async function loadAssets() {
  const spec = await (await read('./manifest.json')).json();
  // Pin reviewed local bytes before importing any SVG nodes into the document.
  if (!/^sha256-[A-Za-z0-9+/]{43}=$/.test(spec.integrity)) throw new Error('Missing rig digest');
  const source = await (await read('./lotus.svg', {integrity: spec.integrity})).text();
  return {spec, source};
}

async function start() {
  const {spec, source} = await loadAssets();
  const svg = new DOMParser().parseFromString(source, 'image/svg+xml').documentElement;
  if (svg.localName !== 'svg') throw new Error('Invalid rig');
  document.querySelector('#rig').append(document.importNode(svg, true));
  let timer;
  let current;
  function dispatch(event) {
    const next = reduce(current, event);
    if (next) select(next);
  }
  function select(state) {
    clearTimeout(timer);
    if (state === current) {
      for (const animation of stage.getAnimations({subtree:true})) animation.currentTime = 0;
    }
    stage.dataset.state = state;
    for (const button of controls.children) {
      button.setAttribute('aria-pressed', String(button.value === state));
    }
    for (const button of events.children) {
      button.setAttribute('aria-disabled', String(!reduce(state, button.value)));
    }
    if (state !== current) status.textContent = 'Current state · ' + spec.states[state];
    current = state;
    if (spec.settleMs[state]) timer = setTimeout(() => dispatch('settle'), spec.settleMs[state]);
  }
  function buttons(container, entries, action) {
    for (const [key, label] of Object.entries(entries)) {
      const button = document.createElement('button');
      button.textContent = label;
      button.value = key;
      button.onclick = () => action(key);
      container.append(button);
    }
  }
  buttons(events, labels, dispatch);
  buttons(controls, spec.states, select);
  stage.onclick = () => dispatch('greet');
  select(spec.initial);
  stage.disabled = false;
}
start().catch(() => { status.textContent = 'Unable to load Lotus. Reload to retry.'; });
