import { expressions, prepareExpression } from './expressions.mjs';
import { loadCatalog, loadAssets } from './assets.mjs';
import { reduce } from './machine.mjs';
import { createMotion } from './motion.mjs';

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
  const motion = createMotion(document.querySelector('#rig svg'), entry.id);
  const pause = document.querySelector('#pause');
  pause.onclick = () => {
    const paused = pause.getAttribute('aria-pressed') !== 'true';
    pause.setAttribute('aria-pressed',String(paused));
    pause.textContent = paused ? 'Resume motion' : 'Pause motion';
    stage.dataset.motionPaused = String(paused);
    samples.dataset.motionPaused = String(paused);
    motion.setPaused(paused);
    for (const animation of samples.getAnimations({subtree:true})) paused ? animation.pause() : animation.play();
  };
  stage.onpointermove = event => {
    if (event.pointerType === 'touch') return;
    const bounds = stage.getBoundingClientRect();
    motion.look((event.clientX - bounds.left) / bounds.width * 6 - 3,
                (event.clientY - bounds.top) / bounds.height * 4 - 2);
  };
  stage.onpointerleave = () => motion.look(0,0);
  const observer = new IntersectionObserver(entries => motion.setVisible(entries[0].isIntersecting));
  observer.observe(stage);
  window.addEventListener('pagehide', event => {
    if (event.persisted) motion.setVisible(false);
    else { observer.disconnect(); motion.dispose(); }
  });
  window.addEventListener('pageshow', event => { if (event.persisted) motion.setVisible(true); });
  const collection = document.querySelector('#collection');
  for (const item of catalog) {
    const link = document.createElement('a');
    link.href = '?flower=' + item.id;
    link.textContent = item.name;
    if (item.id === entry.id) link.setAttribute('aria-current','page');
    collection.append(link);
  }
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
  const expression = document.querySelector('#expression');
  const fixed = document.querySelector('#fixed');
  const surfaces = [stage.querySelector('svg'), ...samples.querySelectorAll('svg')];
  const applyExpression = surfaces.map(prepareExpression);
  for (const [key, pose] of Object.entries(expressions)) expression.add(new Option(pose.name,key));
  function showExpression() {
    for (const apply of applyExpression) apply(expression.value);
    if (current) updateLabels(current);
  }
  function updateLabels(state) {
    const label = spec.states[state] + ' · ' + expressions[expression.value].name;
    status.textContent = label;
    for (const figure of samples.querySelectorAll('figure')) {
      figure.lastElementChild.textContent = label + ' · ' + figure.dataset.size + ' px';
    }
  }
  expression.onchange = showExpression;
  fixed.onchange = () => select(current);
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
    motion.setState(state);
    for (const button of controls.children) {
      button.setAttribute('aria-pressed', String(button.value === state));
    }
    for (const button of events.children) {
      button.setAttribute('aria-disabled', String(!reduce(state, button.value)));
    }
    samples.dataset.state = state;
    updateLabels(state);
    current = state;
    if (!fixed.checked && spec.settleMs[state]) timer = setTimeout(() => dispatch('settle'), spec.settleMs[state]);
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
  showExpression();
  select(spec.initial);
  stage.disabled = false;
}
start().catch(() => { status.textContent = 'Unable to load character. Reload to retry.'; });

