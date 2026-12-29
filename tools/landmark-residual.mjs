import { readFileSync, statSync } from 'node:fs';
import { pathToFileURL } from 'node:url';

const check = (condition, message) => { if (!condition) throw new Error(message); };
const number = (x,min,max) => typeof x === 'number' && Number.isFinite(x) && x >= min && x <= max;
const identifier = x => typeof x === 'string' && /^[a-zA-Z0-9_.-]{1,80}$/.test(x);

function points(map,width,height,label) {
  check(map && typeof map === 'object' && !Array.isArray(map), 'Invalid '+label+' landmarks');
  const entries=Object.entries(map);
  check(entries.length>=3 && entries.length<=512, 'Expected 3–512 '+label+' landmarks');
  for(const [name,point] of entries)
    check(identifier(name) && Array.isArray(point) && point.length===2 &&
      number(point[0],0,width-1) && number(point[1],0,height-1), 'Invalid '+label+' landmark: '+name);
  return new Map(entries);
}

// Coordinates are already in the same registered image frame. Reference baseline
// is an explicit caller-specified length, not a best-fit scale derived from the candidate.
export function auditLandmarks(input) {
  check(input && input.schemaVersion===1 && input.coordinateSpace==='registered-image-pixels', 'Invalid coordinate contract');
  check(input.thresholds && number(input.thresholds.rmsNormalized,0,10) &&
    number(input.thresholds.maxNormalized,0,10) &&
    input.thresholds.rmsNormalized<=input.thresholds.maxNormalized, 'Invalid thresholds');
  check(Array.isArray(input.views) && input.views.length>=2 && input.views.length<=32, 'Expected 2–32 registered views');
  const ids=new Set(), results=[];
  let total=0,count=0,max=0;
  for(const view of input.views) {
    check(view && identifier(view.id) && !ids.has(view.id), 'Invalid or duplicate view id');
    ids.add(view.id);
    check(Number.isInteger(view.width) && Number.isInteger(view.height) &&
      number(view.width,2,32768) && number(view.height,2,32768), 'Invalid image dimensions: '+view.id);
    check(number(view.referenceScalePx,1,Math.hypot(view.width,view.height)), 'Invalid reference scale: '+view.id);
    const reference=points(view.reference,view.width,view.height,'reference');
    const candidate=points(view.candidate,view.width,view.height,'candidate');
    check(reference.size===candidate.size && [...reference.keys()].every(name=>candidate.has(name)),
      'Landmark IDs differ: '+view.id);
    let squares=0,peak=0;
    const landmarks=[...reference.keys()].sort().map(id=>{
      const a=reference.get(id),b=candidate.get(id),dxPx=b[0]-a[0],dyPx=b[1]-a[1];
      const distancePx=Math.hypot(dxPx,dyPx),normalized=distancePx/view.referenceScalePx;
      squares+=normalized**2; peak=Math.max(peak,normalized);
      return {id,dxPx,dyPx,distancePx,normalized};
    });
    const rmsNormalized=Math.sqrt(squares/landmarks.length);
    const passed=rmsNormalized<=input.thresholds.rmsNormalized && peak<=input.thresholds.maxNormalized;
    results.push({id:view.id,referenceScalePx:view.referenceScalePx,count:landmarks.length,rmsNormalized,maxNormalized:peak,passed,landmarks});
    total+=squares; count+=landmarks.length; max=Math.max(max,peak);
  }
  return {schemaVersion:1,coordinateSpace:input.coordinateSpace,thresholds:input.thresholds,
    count,rmsNormalized:Math.sqrt(total/count),maxNormalized:max,passed:results.every(v=>v.passed),views:results};
}

function main(args){
  if(args.length===1 && args[0]==='--help'){
    console.log('Usage: node tools/landmark-residual.mjs INPUT.json\nExit 0: all view gates pass; 1: threshold exceeded; 2: invalid input. Read-only; no image or camera processing.');
    return 0;
  }
  try {
    check(args.length===1,'Expected one JSON input file (see --help)');
    const info=statSync(args[0]);
    check(info.isFile()&&info.size<=1024*1024,'Input must be a file at most 1 MiB');
    const contents=readFileSync(args[0]);
    check(contents.length<=1024*1024,'Input exceeds 1 MiB');
    const report=auditLandmarks(JSON.parse(contents.toString('utf8')));
    console.log(JSON.stringify(report,null,2));
    return report.passed?0:1;
  }catch(error){console.error(error.message);return 2;}
}
if(process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href) process.exitCode=main(process.argv.slice(2));
