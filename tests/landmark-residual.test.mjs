import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync,mkdtempSync,writeFileSync,unlinkSync,rmdirSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {auditLandmarks} from '../tools/landmark-residual.mjs';
const fixture=()=>JSON.parse(readFileSync(new URL('landmark-residual-fixture.json',import.meta.url),'utf8'));
test('multi-view synthetic residuals disclose normalization and signed error',()=>{
  const x=auditLandmarks(fixture());
  assert.equal(x.passed,true);
  assert.equal(x.count,7);
  assert.equal(x.views[0].maxNormalized,.02);
  assert.equal(x.views[0].landmarks.find(p=>p.id==='chin').dxPx,2);
  assert.ok(Math.abs(x.rmsNormalized-Math.sqrt((7/10000+3/6400)/7))<1e-12);
});
test('a single shifted landmark fails max threshold despite other good views',()=>{
  const x=fixture();
  x.views[1].candidate.nose=[263,258];
  const report=auditLandmarks(x);
  assert.equal(report.passed,false);
  assert.equal(report.views[0].passed,true);
  assert.equal(report.views[1].maxNormalized,.0625);
});
test('systematic drift fails RMS even if individual residuals pass maximum',()=>{
  const x=fixture();
  for(const [id,p] of Object.entries(x.views[0].reference)) x.views[0].candidate[id]=[p[0]+3,p[1]];
  const report=auditLandmarks(x);
  assert.equal(report.views[0].maxNormalized,.03);
  assert.equal(report.views[0].passed,false);
});
test('rejects missing or wrong labels, duplicate views, bad coordinates and invalid scales',()=>{
  for(const mutate of [
    x=>delete x.views[0].candidate.chin,
    x=>{delete x.views[0].candidate.chin;x.views[0].candidate.notChin=[250,340];},
    x=>x.views[1].id=x.views[0].id,
    x=>x.views[0].candidate.chin=[-1,0],
    x=>x.views[0].candidate.chin=[NaN,0],
    x=>x.views[0].referenceScalePx=0,
    x=>x.views.splice(1),
    x=>x.thresholds.rmsNormalized=.05,
    x=>x.coordinateSpace='unregistered'
  ]){
    const x=fixture();mutate(x);assert.throws(()=>auditLandmarks(x));
  }
});
test('CLI returns valid JSON without editing fixture; invalid path exits 2',()=>{
  const tool=fileURLToPath(new URL('../tools/landmark-residual.mjs',import.meta.url));
  const path=fileURLToPath(new URL('landmark-residual-fixture.json',import.meta.url));
  const before=readFileSync(path);
  const result=spawnSync(process.execPath,[tool,path],{encoding:'utf8'});
  assert.equal(result.status,0,result.stderr);
  assert.equal(JSON.parse(result.stdout).passed,true);
  assert.deepEqual(readFileSync(path),before);
  assert.equal(spawnSync(process.execPath,[tool,path+'.absent']).status,2);
});

test('CLI emits failing report and exit 1 on threshold exceedance',t=>{
  const tool=fileURLToPath(new URL('../tools/landmark-residual.mjs',import.meta.url));
  const directory=mkdtempSync(join(tmpdir(),'landmark-residual-test-'));
  const path=join(directory,'fail.json');
  t.after(()=>{unlinkSync(path);rmdirSync(directory);});
  const x=fixture();x.views[1].candidate.nose=[263,258];
  writeFileSync(path,JSON.stringify(x));
  const result=spawnSync(process.execPath,[tool,path],{encoding:'utf8'});
  assert.equal(result.status,1,result.stderr);
  assert.equal(JSON.parse(result.stdout).passed,false);
});
