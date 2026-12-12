import { loadCatalog, loadAssets } from './assets.mjs';
import { reduce } from './machine.mjs';

const stage = document.querySelector('#stage');
const controls = document.querySelector('#controls');
const events = document.querySelector('#events');
const status = document.querySelector('#status');
const labels = { start:'Start activity', advance:'Continue', interrupt:'Cancel', fail:'Simulate failure',
  retry:'Retry', dismiss:'Dismiss' };

async function start() {
  const catalog = await loadCatalog();
  const id = new URLSearchParams(location.search).get('flower');
  const entry = catalog.find(item => item.id === id) ?? catalog[0];
  const cast = document.querySelector('#cast');
  for (const item of catalog) cast.add(new Option(item.name, item.id));
  cast.value = entry.id;
  cast.onchange = () => { location.search = '?flower=' + encodeURIComponent(cast.value); };
  document.title = entry.name + ' · Flowers review';
  document.querySelector('#name').textContent = entry.name;
  const review = document.querySelector('#review');
  if (entry.review === 'awaiting-rig') {
    review.textContent = 'Awaiting rig';
    return;
  }
  review.textContent = 'Rig review · ' + entry.gesture;
  document.querySelector('section').setAttribute('aria-label', entry.name + ' preview');
  stage.setAttribute('aria-label', 'Interact with ' + entry.name);
  document.querySelector('#viewer').hidden = false;
  const {spec, source} = await loadAssets(entry);
  const svg = new DOMParser().parseFromString(source, 'image/svg+xml').documentElement;
  if (svg.localName !== 'svg') throw new Error('Invalid rig');
  document.querySelector('#rig').append(document.importNode(svg, true));
  const samples = document.querySelector('#samples');
  for (const tone of ['light', 'dark']) {
    const panel = document.createElement('div');
    panel.className = 'sample ' + tone;
    for (const size of [32, 48, 160]) {
      const figure = document.createElement('figure');
      const copy = svg.cloneNode(true);
      // Keep each inline gradient, clip and use reference local to its instance.
      const prefix = tone + size + '-';
      for (const node of copy.querySelectorAll('*')) {
        for (const attr of [...node.attributes]) {
          if (attr.name === 'id') node.id = prefix + attr.value;
          if (attr.name === 'href') node.setAttribute('href', '#' + prefix + attr.value.slice(1));
          if (attr.value.startsWith('url(#')) node.setAttribute(attr.name, attr.value.replace('#', '#' + prefix));
        }
      }
      copy.setAttribute('width', size);
      copy.setAttribute('aria-hidden', 'true');
      figure.append(copy, document.createElement('figcaption'));
      figure.dataset.size = size;
      panel.append(figure);
    }
    samples.append(panel);
  }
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
    samples.dataset.state = state;
    for (const figure of samples.querySelectorAll('figure')) {
      figure.lastElementChild.textContent = spec.states[state] + ' · ' + figure.dataset.size + ' px';
    }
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
  stage.onclick = event => {
    const bounds = stage.getBoundingClientRect();
    const direction = event.detail && event.clientX < bounds.left + bounds.width / 2 ? -1 : 1;
    for (const surface of [stage, samples]) surface.style.setProperty('--greeting', (3 * direction) + 'deg');
    dispatch('greet');
  };
  select(spec.initial);
  stage.disabled = false;
}
start().catch(() => { status.textContent = 'Unable to load character. Reload to retry.'; });
