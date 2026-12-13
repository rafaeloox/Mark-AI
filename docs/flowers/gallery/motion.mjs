// Native SVG animation. Artwork stays immutable; only wrapper transforms change.
const joint = (selector, pose, origin, delay = 0) => ({selector, pose, origin, delay});
export const profiles = [
  [joint('.cup.left','rotate(-5deg)','160px 242px'),joint('.cup.right','rotate(5deg)','160px 242px',130)],
  [joint('.wings.left','rotate(5deg)','159px 180px'),joint('.wings.right','rotate(-5deg)','159px 180px',160)],
  [joint('.rays','rotate(8deg)','160px 165px')],
  [joint('.flap','rotate(5deg)','163px 165px'),joint('.curl','rotate(2deg)','163px 165px',210)],
  [joint('.halo','scale(1.045)','160px 165px')],
  [joint('.bloom','rotate(4deg)','158px 226px'),joint('.tips','rotate(-3deg)','158px 226px',160)],
  [joint('.tip','scaleY(1.06)','160px 240px'),joint('.side-l','rotate(3deg)','160px 240px',110),joint('.side-r','rotate(-3deg)','160px 240px',210)],
  [joint('.wave-l','translateY(-7px)','160px 170px'),joint('.wave-m','translateY(-5px)','160px 170px',170),joint('.wave-r','translateY(-4px)','160px 170px',340)],
  [joint('.lower-l','rotate(5deg)','160px 172px'),joint('.lower-r','rotate(-5deg)','160px 172px'),joint('.upper','translateY(-5px)','160px 172px',230)],
  [joint('.outer','rotate(3deg)','85px 255px'),joint('.inner','rotate(1.5deg)','85px 255px',160)],
  [joint('.upper','scaleY(.95) translateY(4px)','160px 200px')],
  [joint('.column','rotate(6deg)','181px 155px',150)],
  [joint('.star','rotate(4deg)','140px 239px')],
  [joint('.outer','scale(.97)','160px 166px'),joint('.middle','scale(.95)','160px 166px',150),joint('.inner','scale(.94)','160px 166px',300)],
  [joint('.fan-l','rotate(4deg)','160px 246px'),joint('.fan-r','rotate(-4deg)','160px 246px',100)],
  [joint('.core','translate(5px,-5px)','135px 220px'),joint('.blade','rotate(2deg)','135px 220px',170)],
  [joint('.dots','translateY(-6px)','160px 226px'),joint('.cup-l','rotate(-4deg)','160px 226px',220),joint('.cup-r','rotate(4deg)','160px 226px',220)],
  [joint('.lance','translateX(7px)','146px 209px'),joint('.base','translateX(3px)','146px 209px',220)],
  [joint('.petals','rotate(-4deg)','158px 197px')],
  [joint('.bell','rotate(-5deg)','160px 103px'),joint('.fringe','rotate(4deg)','160px 103px',180)],
  [joint('.band','translate(-5px,-4px)','220px 207px'),joint('.fold','rotate(2deg)','160px 170px',160)],
  [joint('.star','scale(1.05)','160px 163px')],
  [joint('.body-red','rotate(3deg)','115px 244px'),joint('.stripe','rotate(4deg)','115px 244px',160)],
  [joint('.lower-l','rotate(-5deg)','160px 171px'),joint('.lower-r','rotate(5deg)','160px 171px',120)]
];

export function createMotion(svg, id) {
  const index = Number(id.slice(-2)) - 1;
  const profile = profiles[index];
  if (!profile) throw new Error('Unknown motion profile');
  const ns = 'http://www.w3.org/2000/svg';
  function wrap(node, name) {
    const group = document.createElementNS(ns, 'g');
    group.classList.add(name);
    node.before(group);
    group.append(node);
    return group;
  }
  const body = wrap(svg.querySelector('.character'), 'motion-body');
  const eyes = svg.querySelector('.eyes');
  const blink = wrap(eyes, 'motion-blink');
  const gaze = wrap(blink, 'motion-gaze');
  const box = eyes.getBBox();
  blink.style.transformOrigin = `${box.x + box.width / 2}px ${box.y + box.height / 2}px`;
  body.style.transformOrigin = '160px 246px';
  const media = matchMedia('(prefers-reduced-motion: reduce)');
  let animations = [], state = 'idle', paused = false, visible = true, disposed = false;
  function sync() {
    for (const animation of svg.getAnimations({subtree:true})) {
      if (animation.playState === 'finished') continue;
      if (paused || !visible || document.hidden) animation.pause();
      else animation.play();
    }
  }
  function animate(node, frames, duration, iterations = Infinity, delay = 0) {
    const animation = node.animate(frames.map(transform => ({transform})), {
      duration, iterations, delay, easing:'ease-in-out', fill:'both'
    });
    animations.push(animation);
  }
  function render() {
    for (const animation of animations) animation.cancel();
    animations = [];
    gaze.style.transform = '';
    if (disposed || media.matches) return;
    const direction = index % 2 ? -1 : 1;
    const rest = 'translateY(0px) rotate(0deg) scale(1)';
    const poses = {
      idle:[rest,`translateY(-2px) rotate(${direction * .6}deg) scale(1.012,1.018)`,rest],
      thinking:[rest,`translateY(-3px) rotate(${direction * 2}deg) scale(1.01)`,rest],
      executing:[rest,'translateY(-4px) scale(1.015,.985)',rest,'translateY(-2px) scale(.99,1.02)',rest],
      complete:[rest,'translateY(2px) scale(1.045,.95)','translateY(-13px) scale(.98,1.035)','translateY(0px) scale(1.025,.98)',rest],
      interacting:[rest,`translateY(-5px) rotate(${direction * 5}deg)`,`translateY(-3px) rotate(${-direction * 3}deg)`,rest],
      error:[rest,'translateX(-3px) scale(.98)','translateX(3px) scale(.98)','translateX(-1px) scale(.99)',rest]
    };
    const loop = ['idle','thinking','executing'].includes(state);
    animate(body, poses[state], loop ? (state === 'executing' ? 1750 + index * 19 : 3700 + index * 71) : state === 'complete' ? 1100 : 650, loop ? Infinity : 1);
    const blinkAnimation = blink.animate([
      {transform:'scaleY(1)',offset:0}, {transform:'scaleY(1)',offset:.89},
      {transform:'scaleY(.08)',offset:.915}, {transform:'scaleY(1)',offset:.94},
      {transform:'scaleY(1)',offset:1}
    ], {duration:4100 + index * 137, iterations:Infinity});
    animations.push(blinkAnimation);
    if (state !== 'error') for (const item of profile) {
      const node = svg.querySelector(item.selector);
      node.style.transformOrigin = item.origin;
      const peak = state === 'idle' ? .24 : state === 'thinking' ? .58 : 1;
      const pose = item.pose.replace(/-?\d*\.?\d+/g, value => {
        const number = Number(value);
        return String(item.pose.startsWith('scale') ? 1 + (number - 1) * peak : number * peak);
      });
      animate(node,['none',pose,'none'],loop ? (state === 'executing' ? 1800 + index * 23 : 3900 + index * 59) : 720,loop ? Infinity : 1,item.delay);
    }
    sync();
  }
  function onPreference() { render(); }
  media.addEventListener('change', onPreference);
  document.addEventListener('visibilitychange', sync);
  return {
    setState(next) {
      if (!['idle','thinking','executing','complete','interacting','error'].includes(next)) throw new Error('Unknown motion state');
      state = next; render();
    },
    look(x, y) {
      if (disposed || media.matches || paused || !visible || document.hidden) return;
      gaze.style.transform = `translate(${Math.max(-3,Math.min(3,x))}px,${Math.max(-2,Math.min(2,y))}px)`;
    },
    setPaused(value) { paused = Boolean(value); sync(); },
    setVisible(value) { visible = Boolean(value); sync(); },
    dispose() {
      disposed = true;
      for (const animation of animations) animation.cancel();
      media.removeEventListener('change',onPreference);
      document.removeEventListener('visibilitychange',sync);
    }
  };
}
