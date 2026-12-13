async function read(path, options) {
  const response = await fetch(path, options);
  if (!response.ok) throw new Error('Asset unavailable');
  return response;
}

export async function loadCatalog() {
  return (await read('./catalog.json')).json();
}

export async function loadAssets(entry) {
  if (!/^sha256-[A-Za-z0-9+/]{43}=$/.test(entry.integrity) ||
      entry.asset !== 'rigs/' + entry.id + '.svg') throw new Error('Invalid rig');
  const spec = await (await read('./manifest.json')).json();
  const source = await (await read(entry.asset, {integrity:entry.integrity})).text();
  return {spec, source};
}
