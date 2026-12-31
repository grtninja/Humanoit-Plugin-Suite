import test from 'node:test';
import assert from 'node:assert/strict';
import {copyFileSync,mkdirSync,mkdtempSync,readFileSync,rmdirSync,unlinkSync,writeFileSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {spawnSync} from 'node:child_process';

const root=new URL('../',import.meta.url);
function fixture(t){
  const temp=mkdtempSync(join(tmpdir(),'humanoit-catalog-test-'));
  mkdirSync(join(temp,'tools'));
  const files=['README.md','recipes.json','tools/render-catalog.mjs'];
  for(const file of files)copyFileSync(new URL(file,root),join(temp,file));
  t.after(()=>{
    for(const file of files)unlinkSync(join(temp,file));
    rmdirSync(join(temp,'tools'));rmdirSync(temp);
  });
  const manifest=JSON.parse(readFileSync(join(temp,'recipes.json'),'utf8'));
  const save=value=>writeFileSync(join(temp,'recipes.json'),JSON.stringify(value));
  const run=(...args)=>spawnSync(process.execPath,[join(temp,'tools/render-catalog.mjs'),...args],{encoding:'utf8'});
  return {manifest,save,run,temp};
}

test('upstream status and public tool tables are generated from one manifest',t=>{
  const {manifest,save,run,temp}=fixture(t);
  const checked=run('--check');
  assert.equal(checked.status,0,checked.stderr);
  assert.match(checked.stdout,new RegExp(manifest.upstreamContributions.length+' upstream contribution records'));
  manifest.upstreamContributions[0].note='Synthetic updated evidence fixture.';
  save(manifest);
  const stale=run('--check');
  assert.notEqual(stale.status,0);
  assert.match(stale.stderr,/README catalog out of sync/);
  assert.equal(run().status,0);
  assert.equal(run('--check').status,0);
  const readme=readFileSync(join(temp,'README.md'),'utf8');
  assert.match(readme,/Synthetic updated evidence fixture\./);
  assert.match(readme,new RegExp(manifest.catalogMeta.verifiedPublicOn));
  assert.match(readme,new RegExp(manifest.host.sourceSnapshot.main));
});

test('duplicate PRs, invalid states and non-immutable commit IDs are rejected',t=>{
  const {manifest,save,run}=fixture(t);
  for(const patch of [
    {number:manifest.upstreamContributions[0].number},
    {state:'accepted-ish'},
    {commit:'main'}
  ]){
    const clone=structuredClone(manifest);
    Object.assign(clone.upstreamContributions[1],patch);
    save(clone);
    const result=run('--check');
    assert.notEqual(result.status,0);
    assert.match(result.stderr,/Invalid or unsorted upstream contribution/);
  }
});

test('literal pipes are escaped within table cells, line breaks fail closed',t=>{
  const {manifest,save,run,temp}=fixture(t);
  manifest.upstreamContributions[0].note='Synthetic A | B <example>.';
  save(manifest);
  assert.equal(run().status,0);
  const readme=readFileSync(join(temp,'README.md'),'utf8');
  assert.match(readme,/Synthetic A &#124; B &lt;example&gt;\./);
  assert.doesNotMatch(readme,/Synthetic A \| B/);
  assert.equal(run('--check').status,0);
  manifest.upstreamContributions[0].note='Unsafe\nsecond row';
  save(manifest);
  const invalid=run('--check');
  assert.notEqual(invalid.status,0);
  assert.match(invalid.stderr,/Invalid catalog field/);
});

test('verified tag and release snapshot branches render without changing compatibility baseline',t=>{
  const {manifest,save,run,temp}=fixture(t);
  manifest.host.sourceSnapshot.releaseTagVerified=true;
  manifest.host.sourceSnapshot.releaseRecordVerified=true;
  save(manifest);
  assert.equal(run().status,0);
  const readme=readFileSync(join(temp,'README.md'),'utf8');
  assert.match(readme,/Matching GitHub version tag: verified; published release record: verified\./);
  assert.ok(readme.includes('The original recipe compatibility baseline remains '+manifest.host.baseline));
  assert.equal(run('--check').status,0);
});

test('duplicate catalog or contribution block markers are rejected',t=>{
  const {run,temp}=fixture(t),file=join(temp,'README.md');
  const original=readFileSync(file,'utf8');
  for(const [marker,error] of [
    ['<!-- BEGIN GENERATED TOOL CATALOG -->',/Invalid README catalog markers/],
    ['<!-- END GENERATED TOOL CATALOG -->',/Invalid README catalog markers/],
    ['<!-- BEGIN GENERATED UPSTREAM CONTRIBUTIONS -->',/Invalid README upstream contribution markers/],
    ['<!-- END GENERATED UPSTREAM CONTRIBUTIONS -->',/Invalid README upstream contribution markers/]
  ]){
    writeFileSync(file,original+'\n'+marker+'\n');
    const duplicate=run('--check');
    assert.notEqual(duplicate.status,0);
    assert.match(duplicate.stderr,error);
  }
});

test('new reviewed entries retain immutable pins and separate verification date',t=>{
  const {manifest,save,run,temp}=fixture(t);
  const items=Object.entries(manifest.catalog).filter(([,x])=>x.review);
  assert.equal(items.length,5);
  const readme=readFileSync(join(temp,'README.md'),'utf8');
  for(const [id,entry] of items){
    assert.ok(readme.includes('https://github.com/'+id+'/tree/'+entry.review.commit));
    assert.ok(readme.includes('reviewed '+entry.review.checkedOn));
  }
  assert.match(readme,/52 checked on 2026-12-28; 5 additional repositories/);
  const [id]=items[0];
  manifest.catalog[id].review.commit='main';
  save(manifest);
  const result=run('--check');
  assert.notEqual(result.status,0);
  assert.match(result.stderr,/Invalid source review/);
});

test('upstream workflow authors and proposal boundaries are generated independently',t=>{
  const {manifest,save,run,temp}=fixture(t);
  assert.equal(run('--check').status,0);
  const readme=readFileSync(join(temp,'README.md'),'utf8');
  assert.match(readme,/Relevant upstream workflows from other contributors/);
  assert.match(readme,/#257\]\(https:\/\/github\.com\/azakhary\/humanoit\/issues\/257\) \| Proposal \(open issue; no implementation commit\)/);
  assert.match(readme,/#258\]\(https:\/\/github\.com\/azakhary\/humanoit\/pull\/258\) \| Open PR/);
  assert.match(readme,/#150\]\(https:\/\/github\.com\/azakhary\/humanoit\/pull\/150\) \| Closed, not merged/);
  assert.match(readme,/@8Maverik8/);
  const index=manifest.upstreamWorkflows.findIndex(item=>item.number===257);
  manifest.upstreamWorkflows[index].commit='a'.repeat(40);
  save(manifest);
  assert.notEqual(run('--check').status,0);
  assert.match(run('--check').stderr,/Invalid upstream workflow state or evidence/);
});

test('workflow rows reject false attribution, duplicate contribution IDs and non-immutable evidence',t=>{
  const {manifest,save,run}=fixture(t);
  for(const patch of [{author:'grtninja'},{number:manifest.upstreamContributions[0].number},{commit:'main'},{state:'proposal'}]){
    const clone=structuredClone(manifest);
    Object.assign(clone.upstreamWorkflows[0],patch);
    save(clone);
    assert.notEqual(run('--check').status,0);
    assert.match(run('--check').stderr,/Invalid .*upstream workflow/);
  }
});
