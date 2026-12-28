import { readFileSync, writeFileSync } from 'node:fs';

const root = new URL('../', import.meta.url);
const read = relative => readFileSync(new URL(relative, root), 'utf8').replace(/^\uFEFF/, '').replace(/\r\n/g, '\n');
const manifest = JSON.parse(read('recipes.json'));
const labels = {
  'asset-inventory':'Asset QA & exchange','hands':'Hands & expressions','hair':'Hair & grooms',
  'garment-patterns':'Garment patterns','cloth':'Cloth & simulation','cloth-research':'Cloth research',
  'body':'Body & face','materials':'Materials & authoring','rig-motion':'Rig & motion',
  'editor-core':'Editor foundations','neural-render':'Rendering research','related-editors':'Related projects',
  'blender-agent-tools':'Blender agent tools','rig-motion-research':'Rig & motion'
};
const clean = s => {
  if (typeof s !== 'string'||!s.trim()||/[\r\n|]/.test(s)) throw new Error('Invalid catalog field');
  return s.replace(/</g,'&lt;').replace(/>/g,'&gt;');
};
const key = id=>id.toLowerCase();
const catalog = new Map();
for (const [id,entry] of Object.entries(manifest.catalog)) {
  if (!/^[\w.-]+\/[\w.-]+$/.test(id)||catalog.has(key(id))) throw new Error('Duplicate/invalid project: '+id);
  catalog.set(key(id),{id,...entry});
}
const rows = [], used = new Set();
function row(id, category) {
  if (used.has(key(id))) return;
  const x=catalog.get(key(id)); if(!x) throw new Error('Missing catalog project: '+id);
  used.add(key(id));
  const license=x.license==='NOASSERTION'?'Verify upstream':clean(x.license);
  rows.push('| '+clean(category)+' | ['+clean(x.name)+'](https://github.com/'+x.id+') | '+clean(x.purpose)+' | '+clean(x.role)+' | '+license+' |');
}
row(manifest.catalogMeta.suite,'Forgekeeper integration');
row(manifest.host.repository.replace(/^https:\/\/github\.com\//,''),'Character editor');
for (const module of manifest.modules) {
  if(!labels[module.id]) throw new Error('Missing category label: '+module.id);
  for(const id of module.projects) row(id,labels[module.id]);
}
if (used.size!==catalog.size) throw new Error('Unmapped catalog entries: '+[...catalog.keys()].filter(x=>!used.has(x)).join(', '));
if (!/^\d{4}-\d{2}-\d{2}$/.test(manifest.catalogMeta.verifiedPublicOn)) throw new Error('Invalid verification date');
const begin='<!-- BEGIN GENERATED TOOL CATALOG -->',end='<!-- END GENERATED TOOL CATALOG -->';
const block=[begin,'## Public ecosystem tooling catalog','',
  '**'+rows.length+' public repositories** checked on '+manifest.catalogMeta.verifiedPublicOn+'. Each link goes to the project’s own repository. The table describes catalog roles, not claims that each tool is installed, compatible or integrated. License labels are repository metadata only; verify code, model, data, asset and distribution terms separately. “Verify upstream” is not an open-source license grant.','',
  '| Category | Public project | What it does | Integration status / boundary | Repository license |',
  '|---|---|---|---|---|',...rows,'',end].join('\n');
let readme=read('README.md');
if(readme.includes(begin)||readme.includes(end)){
  const a=readme.indexOf(begin),b=readme.indexOf(end);
  if(a<0||b<a||readme.indexOf(begin,a+1)>=0||readme.indexOf(end,b+1)>=0)throw new Error('Invalid README catalog markers');
  readme=readme.slice(0,a)+block+readme.slice(b+end.length);
}else{
  if(!readme.includes('## Recipe contract'))throw new Error('README section missing');
  readme=readme.replace('## Recipe contract',block+'\n\n## Recipe contract');
}
if(process.argv.includes('--check')){
  if(readme!==read('README.md'))throw new Error('README catalog out of sync; run node tools/render-catalog.mjs');
  console.log('Verified '+rows.length+' public README rows, exact manifest coverage, and no duplicate projects.');
}else{
  writeFileSync(new URL('README.md',root),readme);
  console.log('Updated '+rows.length+' public README table rows.');
}