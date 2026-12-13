import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createMotion, profiles } from './motion.mjs';

// DOM-independent lifecycle checks: transitions must cancel old animations,
// pause must survive state changes, and reduced motion must allocate no animation.
class Node {
  constructor() { this.style={}; this.classList={add(){}}; this.animations=[]; }
  before() {}
  append() {}
  getBBox() { return {x:140,y:150,width:50,height:32}; }
  animate(frames,options) {
    const animation = {frames,options,playState:'running',cancelled:false,
      cancel(){this.cancelled=true;this.playState='idle';},
      pause(){this.playState='paused';},play(){this.playState='running';}};
    this.animations.push(animation);
    return animation;
  }
}
for (let i=0;i<24;i++) {
  const id='flower-'+String(i+1).padStart(2,'0');
  const source=readFileSync(new URL('./rigs/'+id+'.svg',import.meta.url),'utf8');
  const nodes=new Map();
  for (const selector of ['.character','.eyes',...profiles[i].map(j=>j.selector)]) {
    const classes=selector.split('.').filter(Boolean);
    assert([...source.matchAll(/<g class="([^"]+)"/g)].some(m=>classes.every(c=>m[1].split(' ').includes(c))),id+' missing '+selector);
    nodes.set(selector,new Node());
  }
  const wrappers=[];
  const media={matches:false,addEventListener(n,f){this.listener=f;},removeEventListener(){this.removed=true;}};
  const listeners=new Map();
  globalThis.document={hidden:false,createElementNS(){const n=new Node();wrappers.push(n);return n;},
    addEventListener(n,f){listeners.set(n,f);},removeEventListener(n){listeners.delete(n);}};
  globalThis.matchMedia=()=>media;
  const svg={querySelector(s){assert(nodes.has(s));return nodes.get(s);},
    getAnimations(){return [...nodes.values(),...wrappers].flatMap(n=>n.animations).filter(a=>!a.cancelled);}};
  const motion=createMotion(svg,id);
  for (const state of ['idle','thinking','executing','complete','interacting','error']) {
    const previous=svg.getAnimations();
    motion.setState(state);
    assert(previous.every(a=>a.cancelled),id+' leaked animation');
    assert(svg.getAnimations().length>=2);
  }
  motion.look(100,-100);
  assert.equal(wrappers[2].style.transform,'translate(3px,-2px)');
  motion.setPaused(true);
  motion.setState('executing');
  assert(svg.getAnimations().every(a=>a.playState==='paused'));
  motion.setPaused(false);
  assert(svg.getAnimations().every(a=>a.playState==='running'));
  motion.setVisible(false);
  assert(svg.getAnimations().every(a=>a.playState==='paused'));
  motion.setVisible(true);
  document.hidden=true;listeners.get('visibilitychange')();
  assert(svg.getAnimations().every(a=>a.playState==='paused'));
  document.hidden=false;listeners.get('visibilitychange')();
  media.matches=true;media.listener();
  assert.equal(svg.getAnimations().length,0);
  for(const state of ['idle','thinking','executing','complete','interacting','error']) motion.setState(state);
  assert.equal(svg.getAnimations().length,0);
  media.matches=false;media.listener();
  assert(svg.getAnimations().length>=2);
  assert.throws(()=>motion.setState('invalid'));
  motion.dispose();
  assert.equal(svg.getAnimations().length,0);
  assert.equal(listeners.size,0);assert(media.removed);
}
console.log('PASS 24 motion profiles: six states, cancellation, pause, visibility, reduced motion, cleanup');
