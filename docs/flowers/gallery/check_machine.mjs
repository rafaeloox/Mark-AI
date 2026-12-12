import assert from 'node:assert/strict';
import { reduce } from './machine.mjs';

function route(events) {
  let state = 'idle';
  return events.map(event => state = reduce(state, event) ?? state);
}
assert.deepEqual(route(['start','advance','advance','settle']), ['thinking','executing','complete','idle']);
assert.deepEqual(route(['start','fail','greet','retry','interrupt']), ['thinking','error','error','thinking','idle']);
assert.deepEqual(route(['start','advance','fail','dismiss']), ['thinking','executing','error','idle']);
assert.deepEqual(route(['start','greet','greet','settle']), ['thinking','interacting','interacting','idle']);
assert.equal(reduce('idle','settle'), null);
assert.equal(reduce('error','advance'), null);
