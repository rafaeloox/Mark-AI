// null means the event has no effect, including on pending timers.
const transitions = {
  idle: { start: 'thinking', greet: 'interacting' },
  thinking: { advance: 'executing', interrupt: 'idle', fail: 'error', greet: 'interacting' },
  executing: { advance: 'complete', interrupt: 'idle', fail: 'error', greet: 'interacting' },
  complete: { settle: 'idle', greet: 'interacting' },
  interacting: { settle: 'idle', greet: 'interacting', interrupt: 'idle' },
  error: { retry: 'thinking', dismiss: 'idle' }
};

export function reduce(state, event) {
  const row = transitions[state];
  return row && Object.hasOwn(row, event) ? row[event] : null;
}
