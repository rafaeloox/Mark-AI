// Coordinates describe one eye in its original bounding box (0–1).
// An absent outline retains the approved path, including its individual slant.
export const expressions = {
  neutral: {name:'Neutral', posture:'none'},
  curious: {name:'Curious', posture:'rotate(-7deg)', left:'translateY(-14%) scale(.85,1.18)', right:'translateY(8%) scale(1,.76)'},
  surprised: {name:'Surprised', posture:'translateY(-5px) scale(.96,1.055)', left:'scale(1.42,1.16)', right:'scale(1.42,1.16)',
    outline:'M.5 0 C1 0 1 .25 1 .5 S1 1 .5 1 S0 .75 0 .5 S0 0 .5 0Z'},
  happy: {name:'Happy', posture:'translateY(-2px) scale(1.06,.95)',
    outline:'M-.16 .65 Q.45 -.4 1.16 .65 Q1.22 .9 .98 .85 Q.5 .2 .03 .85 Q-.2 .92 -.16 .65Z'},
  focused: {name:'Focused', posture:'skewX(-4deg) scale(1.025,.98)',
    outline:'M0 .25 L1 .48 L1 .62 Q.93 .85 .52 .85 Q.1 .85 0 .66Z', mirror:true},
  confused: {name:'Confused', posture:'rotate(8deg)', left:'rotate(-25deg) scale(1.15,.46)', right:'translateY(-16%) rotate(12deg) scale(.84,1.13)'},
  worried: {name:'Worried', posture:'translateY(4px) scale(.92,.95)',
    outline:'M0 .53 Q.08 .36 .4 .29 L1 .05 L1 .62 Q.95 .96 .53 .96 Q.08 .96 0 .7Z', mirror:true}
};

export function prepareExpression(svg) {
  const ns = svg.namespaceURI;
  // Wrap the outer motion group when mounted. State and expression never write
  // the same transform, even when the state animation is running or paused.
  const posture = document.createElementNS(ns,'g');
  posture.classList.add('expression-posture');
  const outer = svg.querySelector('.motion-body') || svg.querySelector('.character');
  outer.before(posture);
  posture.append(outer);
  const eyes = [...svg.querySelectorAll('.eyes > path')]
    .map(path => ({path,box:path.getBBox(),original:path.getAttribute('d')}))
    .sort((a,b) => a.box.x-b.box.x);
  return key => {
    const pose = expressions[key];
    posture.style.transform = pose.posture;
    for (const [i, eye] of eyes.entries()) {
      const {path,box,original} = eye;
      if (pose.outline) {
        path.setAttribute('d',pose.outline);
        const flip = i === 1 && pose.mirror;
        path.setAttribute('transform',`translate(${box.x+(flip?box.width:0)} ${box.y}) scale(${flip?-box.width:box.width} ${box.height})`);
      } else {
        path.setAttribute('d',original);
        path.removeAttribute('transform');
      }
      // A CSS transform on the path would override its SVG coordinate mapping.
      const parent = path.parentNode;
      let wrapper = parent;
      if (!parent.classList.contains('expression-eye')) {
        wrapper = document.createElementNS(ns,'g');
        wrapper.classList.add('expression-eye');
        path.before(wrapper);
        wrapper.append(path);
      }
      wrapper.style.transform = (i === 0 ? pose.left : pose.right) || 'none';
    }
    svg.dataset.expression = key;
  };
}
