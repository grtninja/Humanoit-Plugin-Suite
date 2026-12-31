import { readFileSync, writeFileSync } from 'node:fs';

const root = new URL('../', import.meta.url);
const read = relative => readFileSync(new URL(relative, root), 'utf8').replace(/^\uFEFF/, '').replace(/\r\n/g, '\n');
const manifest = JSON.parse(read('recipes.json'));
const labels = {
  'asset-inventory':'Asset QA & exchange','hands':'Hands & expressions','hair':'Hair & grooms',
  'garment-patterns':'Garment patterns','cloth':'Cloth & simulation','cloth-research':'Cloth research',
  'body':'Body & face','materials':'Materials & authoring','rig-motion':'Rig & motion',
  'editor-core':'Editor foundations','neural-render':'Rendering research','related-editors':'Related projects',
  'blender-agent-tools':'Blender agent tools','rig-motion-research':'Rig & motion',
  'character-research':'Character research','deployment-research':'Deployment & printing'
};
const clean = s => {
  if (typeof s !== 'string'||!s.trim()||/[\r\n]/.test(s)) throw new Error('Invalid catalog field');
  return s.replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/\|/g,'&#124;');
};
const key = id=>id.toLowerCase();
const catalog = new Map();
for (const [id,entry] of Object.entries(manifest.catalog)) {
  if (!/^[\w.-]+\/[\w.-]+$/.test(id)||catalog.has(key(id))) throw new Error('Duplicate/invalid project: '+id);
  catalog.set(key(id),{id,...entry});
}
const rows = [], used = new Set(), reviews = [];
function row(id, category) {
  if (used.has(key(id))) return;
  const x=catalog.get(key(id)); if(!x) throw new Error('Missing catalog project: '+id);
  used.add(key(id));
  const license=x.license==='NOASSERTION'?'Verify upstream':clean(x.license);
  let evidence='';
  if(x.review!==undefined){
    if(!x.review||!/^[a-f0-9]{40}$/.test(x.review.commit)||!/^\d{4}-\d{2}-\d{2}$/.test(x.review.checkedOn))
      throw new Error('Invalid source review: '+x.id);
    reviews.push(x.review.checkedOn);
    evidence=' ([reviewed '+x.review.checkedOn+' @ '+x.review.commit.slice(0,7)+'](https://github.com/'+x.id+'/tree/'+x.review.commit+'))';
  }
  rows.push('| '+clean(category)+' | ['+clean(x.name)+'](https://github.com/'+x.id+') | '+clean(x.purpose)+' | '+clean(x.role)+evidence+' | '+license+' |');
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
const coverage=reviews.length?'**'+rows.length+' public repositories:** '+(rows.length-reviews.length)+' checked on '+manifest.catalogMeta.verifiedPublicOn+'; '+reviews.length+' additional repositories reviewed at the pinned commits and dates linked below.':'**'+rows.length+' public repositories** checked on '+manifest.catalogMeta.verifiedPublicOn+'.';
const block=[begin,'## Public ecosystem tooling catalog','',
  coverage+' Each link goes to the project’s own repository. The table describes catalog roles, not claims that each tool is installed, compatible or integrated. License labels are repository metadata only; verify code, model, data, asset and distribution terms separately. “Verify upstream” is not an open-source license grant.','',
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
const snapshot=manifest.host.sourceSnapshot,contributions=manifest.upstreamContributions;
const hash=sha=>typeof sha==='string'&&/^[a-f0-9]{40}$/.test(sha);
if(!snapshot||!/^\d{4}-\d{2}-\d{2}$/.test(snapshot.checkedOn)||!/^\d+\.\d+\.\d+$/.test(snapshot.version)||
   !hash(snapshot.main)||!hash(snapshot.dev)||typeof snapshot.releaseTagVerified!=='boolean'||
   typeof snapshot.releaseRecordVerified!=='boolean'||!Array.isArray(contributions)||!contributions.length)
  throw new Error('Invalid upstream contribution snapshot');
const host=manifest.host.repository,prUrl=n=>host+'/pull/'+n,commitUrl=sha=>host+'/commit/'+sha;
let number=0,merged=0,open=0;
const statusRows=contributions.map(item=>{
  if(!Number.isSafeInteger(item.number)||item.number<=number||!['open','merged'].includes(item.state)||!hash(item.commit))
    throw new Error('Invalid or unsorted upstream contribution: '+item.number);
  number=item.number;
  if(item.reviewComment!==undefined&&(!Number.isSafeInteger(item.reviewComment)||item.reviewComment<=0))
    throw new Error('Invalid upstream review comment: '+number);
  if(item.relatedIssue!==undefined&&(!Number.isSafeInteger(item.relatedIssue)||item.relatedIssue<=0))
    throw new Error('Invalid related upstream issue: '+number);
  if(item.state==='merged')merged++;else open++;
  const evidence=item.state==='merged'?commitUrl(item.commit):prUrl(number)+'/commits/'+item.commit;
  const issue=item.relatedIssue?' ([issue #'+item.relatedIssue+']('+host+'/issues/'+item.relatedIssue+'))':'';
  const review=item.reviewComment?' ([upstream review]('+prUrl(number)+'#issuecomment-'+item.reviewComment+'))':'';
  return '| '+clean(item.title)+' | [#'+number+']('+prUrl(number)+') | '+(item.state==='merged'?'Merged':'Open')+
    ' · ['+item.commit.slice(0,7)+']('+evidence+') | '+clean(item.note)+issue+review+' |';
});
// Keep other contributors' PRs and proposal issues distinct from Forgekeeper's own work.
const workflows=manifest.upstreamWorkflows;
if(!Array.isArray(workflows)||!workflows.length)throw new Error('Missing upstream workflow records');
const contributionNumbers=new Set(contributions.map(item=>item.number));
let lastWorkflow=0;
const workflowRows=workflows.map(item=>{
  if(!Number.isSafeInteger(item.number)||item.number<=lastWorkflow||contributionNumbers.has(item.number)||
     typeof item.author!=='string'||!/^[A-Za-z0-9-]+$/.test(item.author)||item.author.toLowerCase()==='grtninja')
    throw new Error('Invalid or unattributed upstream workflow: '+item.number);
  lastWorkflow=item.number;
  const isProposal=item.kind==='issue'&&item.state==='proposal'&&item.commit===undefined;
  const isPR=item.kind==='pr'&&['open','merged','closed-unmerged'].includes(item.state)&&hash(item.commit);
  if(!isProposal&&!isPR)throw new Error('Invalid upstream workflow state or evidence: '+item.number);
  const url=isProposal?host+'/issues/'+item.number:prUrl(item.number);
  const evidence=isProposal?'Proposal (open issue; no implementation commit)':
    ({open:'Open PR',merged:'Merged', 'closed-unmerged':'Closed, not merged'})[item.state]+' – ['+item.commit.slice(0,7)+']('+
    (item.state==='merged'?commitUrl(item.commit):url+'/commits/'+item.commit)+')';
  return '| '+clean(item.title)+' | [@'+item.author+'](https://github.com/'+item.author+') | [#'+item.number+']('+url+') | '+evidence+' | '+clean(item.note)+' |';
});
const catalogPR=contributions.find(item=>item.number===203&&item.state==='merged');
if(!catalogPR)throw new Error('Missing merged catalog provenance');
const statusBegin='<!-- BEGIN GENERATED UPSTREAM CONTRIBUTIONS -->',statusEnd='<!-- END GENERATED UPSTREAM CONTRIBUTIONS -->';
const statusBlock=[statusBegin,'### Upstream catalog and contributions','',
  'The community extension recipe reference was accepted in [PR #203]('+prUrl(203)+'). Read the [upstream Companion documentation at the checked main commit]('+host+'/blob/'+snapshot.main+'/docs/companion.md#community-extension-recipes) and its [immutable merge commit]('+commitUrl(catalogPR.commit)+'). This is acknowledgment of the independent catalog, not certification of every listed tool as an installed plugin.','',
  '**'+snapshot.checkedOn+' upstream snapshot:** ['+'main '+snapshot.main.slice(0,7)+']('+commitUrl(snapshot.main)+') and ['+'dev '+snapshot.dev.slice(0,7)+']('+commitUrl(snapshot.dev)+') declare source version **'+snapshot.version+'**. Matching GitHub version tag: '+(snapshot.releaseTagVerified?'verified':'not observed')+'; published release record: '+(snapshot.releaseRecordVerified?'verified':'not observed')+'. The original recipe compatibility baseline remains '+clean(manifest.host.baseline)+'; the source version observation is not a compatibility or installed-build claim.','',
  '**'+merged+' merged, '+open+' open** contributions at this snapshot. Merged rows were verified in both checked branches; open rows link to their exact PR heads.','',
  '| Contribution | Upstream PR | State / immutable commit | Scope / evidence |','|---|---|---|---|',...statusRows,'',
  '#### Relevant upstream workflows from other contributors','',
  'These are separately attributed host capabilities and proposals, not Forgekeeper contributions or installed adapters. Open PR heads and proposal issues are reference-only; merged entries were checked in both branches.','',
  '| Workflow | Contributor | Upstream | State / evidence | Boundary |','|---|---|---|---|---|',...workflowRows,'',
  'Merged means accepted upstream, not proof of a distributed package, local deployment or runtime compatibility. The original catalog verification date remains '+manifest.catalogMeta.verifiedPublicOn+'; later reviewed additions carry individual dated pins. Tool maturity and licensing are independent of contribution status.','',statusEnd].join('\n');
const sa=readme.indexOf(statusBegin),sb=readme.indexOf(statusEnd);
if(sa<0||sb<sa||readme.indexOf(statusBegin,sa+1)>=0||readme.indexOf(statusEnd,sb+1)>=0)
  throw new Error('Invalid README upstream contribution markers');
readme=readme.slice(0,sa)+statusBlock+readme.slice(sb+statusEnd.length);
if(process.argv.includes('--check')){
  if(readme!==read('README.md'))throw new Error('README catalog out of sync; run node tools/render-catalog.mjs');
  console.log('Verified '+rows.length+' public README rows, exact manifest coverage, no duplicate projects, and '+contributions.length+' upstream contribution records and '+workflows.length+' separately attributed workflow records.');
}else{
  writeFileSync(new URL('README.md',root),readme);
  console.log('Updated '+rows.length+' public README table rows and '+contributions.length+' upstream contribution records and '+workflows.length+' separately attributed workflow records.');
}