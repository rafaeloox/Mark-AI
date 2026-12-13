// Export transparent idle SVGs and portable interactive reviews without dependencies.
import { profiles } from './motion.mjs';
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import { join, resolve } from 'node:path';

const root = fileURLToPath(new URL('.', import.meta.url));
const destination = resolve(process.argv[2] ?? 'flowers-export');
await mkdir(join(destination,'animated-svg'),{recursive:true});
const catalog = JSON.parse(await readFile(join(root,'catalog.json'),'utf8'));
for (const [index, entry] of catalog.entries()) {
  const source = await readFile(join(root,entry.asset),'utf8');
  const direction = index % 2 ? -1 : 1;
  let css = `.character{transform-origin:160px 246px;animation:float ${3700+index*71}ms ease-in-out infinite}
    .eyes{transform-box:fill-box;transform-origin:center;animation:blink ${4100+index*137}ms ease-in-out infinite}
    @keyframes float{0%,100%{transform:none}50%{transform:translateY(-2px) rotate(${direction*.6}deg) scale(1.012,1.018)}}
    @keyframes blink{0%,89%,94%,100%{transform:scaleY(1)}91.5%{transform:scaleY(.08)}}`;
  for (const [number, item] of profiles[index].entries()) {
    const pose = item.pose.replace(/-?\d*\.?\d+/g, value => {
      const n = Number(value);
      return String(item.pose.startsWith('scale') ? 1 + (n - 1) * .24 : n * .24);
    });
    css += `${item.selector}{transform-origin:${item.origin};animation:joint${number} ${3900+index*59}ms ease-in-out ${item.delay}ms infinite}
      @keyframes joint${number}{0%,100%{transform:none}50%{transform:${pose}}}`;
  }
  css += '@media(prefers-reduced-motion:reduce){*{animation:none!important}}';
  const svg = source.replace('class="'+entry.id+'"','class="'+entry.id+'" role="img" aria-label="'+entry.name+' animated"')
    .replace(/(<svg[^>]*>)/,'$1\n<title>'+entry.name+'</title><style>'+css+'</style>');
  await writeFile(join(destination,'animated-svg',entry.id+'.svg'),svg);
}
console.log(`Exported ${catalog.length} transparent animated SVGs to ${destination}`);
