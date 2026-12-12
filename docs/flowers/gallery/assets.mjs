async function read(path, options) {
  const response = await fetch(path, options);
  if (!response.ok) throw new Error('Asset unavailable');
  return response;
}

export async function loadAssets() {
  const spec = await (await read('./manifest.json')).json();
  // Pin reviewed local bytes before importing any SVG nodes into the document.
  if (!/^sha256-[A-Za-z0-9+/]{43}=$/.test(spec.integrity)) throw new Error('Missing rig digest');
  const source = await (await read('./lotus.svg', {integrity: spec.integrity})).text();
  return {spec, source};
}
