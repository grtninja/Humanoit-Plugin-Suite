import { readFileSync } from 'node:fs';
const manifest = JSON.parse(readFileSync(new URL('../recipes.json',import.meta.url),'utf8').replace(/^\uFEFF/,''));
const states = new Set(['adapter-candidate','reference','mixed','research-only','upstream-documented','upstream-pr','upstream-merged']);
const ids = new Set();
for (const module of manifest.modules) {
  if (ids.has(module.id) || !states.has(module.status) || !module.projects.length) throw new Error('Invalid or duplicate module: '+module.id);
  ids.add(module.id);
  for (const project of module.projects) if (!/^[\w.-]+\/[\w.-]+$/.test(project)) throw new Error('Invalid source: '+project);
  console.log(module.id+' ['+module.status+']: '+module.projects.length+' source(s)');
}
console.log('Validated '+ids.size+' recipe modules. No installation executed.');
