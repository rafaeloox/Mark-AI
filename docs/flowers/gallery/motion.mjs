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
      idle:[rest,`translateY(-9px) rotate(${direction * 2.5}deg) scale(1.035,1.045)`,rest],
      thinking:[rest,`translateY(-6px) rotate(${direction * 5}deg) scale(1.04)`,rest],
      executing:[rest,'translateY(-20px) scale(1.07,.92)',rest,'translateY(-8px) scale(.94,1.08)',rest],
      complete:[rest,'translateY(8px) scale(1.12,.84)','translateY(-34px) scale(.96,1.12)','translateY(0px) scale(1.08,.92)',rest],
      interacting:[rest,`translateY(-14px) rotate(${direction * 12}deg) scale(1.08)`,`translateY(-8px) rotate(${-direction * 8}deg) scale(1.03)`,rest],
      error:[rest,'translateX(-12px) rotate(-7deg) scale(.96)','translateX(12px) rotate(7deg) scale(.96)','translateX(-5px) rotate(-3deg)',rest]
    };
    const loop = ['idle','thinking','executing'].includes(state);
    animate(body, poses[state], loop ? (state === 'idle' ? 2400 + index * 33 : state === 'executing' ? 820 + index * 17 : 1650 + index * 29) : state === 'complete' ? 850 : 560, loop ? Infinity : 1);
    const blinkAnimation = blink.animate([
      {transform:'scaleY(1)',offset:0}, {transform:'scaleY(1)',offset:.89},
      {transform:'scaleY(.08)',offset:.915}, {transform:'scaleY(1)',offset:.94},
      {transform:'scaleY(1)',offset:1}
    ], {duration:4100 + index * 137, iterations:Infinity});
    animations.push(blinkAnimation);
    if (state !== 'error') for (const item of profile) {
      const node = svg.querySelector(item.selector);
      node.style.transformOrigin = item.origin;
      const peak = state === 'idle' ? .78 : state === 'thinking' ? 1.35 : 1.85;
      const pose = item.pose.replace(/-?\d*\.?\d+/g, value => {
        const number = Number(value);
        return String(item.pose.startsWith('scale') ? 1 + (number - 1) * peak : number * peak);
      });
      animate(node,['none',pose,'none'],loop ? (state === 'idle' ? 2100 + index * 31 : state === 'executing' ? 620 + index * 13 : 1450 + index * 23) : 650,loop ? Infinity : 1,item.delay * .55);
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
