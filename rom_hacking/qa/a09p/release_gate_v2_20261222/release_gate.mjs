// Comprobaciones de trazas y cobertura. No abre ni modifica archivos de juego.
import fs from 'node:fs';
import {pathToFileURL} from 'node:url';
export const DLC_IDS=Object.freeze(Array.from({length:18},(_,i)=>'DL_JP_'+String(i).padStart(2,'0')+'.EDAT'));
export const ISO_CASES=Object.freeze(['assembly_names','assembly_sort','item_results','hud_numbers','skill_banner','dialogue_pagination','language','terminology','centered_narration','adell_title','visual_language','font_baseline','audio_enter','audio_exit']);
export const DLC_CASES=Object.freeze(['skill_banner','dialogue_pagination','language','terminology','adell_title','visual_language','font_baseline','audio_enter','audio_exit']);
const sha=s=>typeof s==='string'&&/^[a-f0-9]{64}$/i.test(s);
const required=(condition,msg)=>{if(!condition)throw Error(msg)};
/** A BGM trace is normalized engine telemetry, not a sound recording.
 * Events: start/stop/gain for BGM instances with explicit gain [0,1].
 * Allow a crossfade only where declared by the reference route. */
export function analyzeBgm({startMs,endMs,events,allowedCrossfades=[],complete}, {audibleThreshold=0.001,minOverlapMs=40}={}){
  required(Number.isFinite(startMs)&&Number.isFinite(endMs)&&endMs>startMs,'Invalid observation window');
  required(Number.isFinite(audibleThreshold)&&audibleThreshold>=0&&audibleThreshold<1&&Number.isFinite(minOverlapMs)&&minOverlapMs>=0,'Invalid thresholds');
  if(complete!==true||!Array.isArray(events)||!events.some(e=>e.bus==='BGM'&&e.op==='start'&&e.gain>audibleThreshold))return {status:'MISSING_TRACE',reason:'Start/stop/gain telemetry incomplete or no audible BGM start'};
  const spans=[],active=new Map();let prev=startMs;
  const cross=allowedCrossfades.map(x=>{required(Number.isFinite(x.from)&&Number.isFinite(x.to)&&x.from>=startMs&&x.to<=endMs&&x.from<x.to&&Array.isArray(x.tracks)&&x.tracks.length===2&&x.tracks[0]!==x.tracks[1],'Invalid permitted crossfade');return x});
  function observe(t){
    if(t<=prev)return;
    const audible=[...active.values()].filter(x=>x.gain>audibleThreshold);
    if(audible.length>1){
      const tracks=[...new Set(audible.map(a=>a.track))];
      // Only distinct tracks and exactly 2 instances can be an approved crossfade.
      const allowed=audible.length===2&&tracks.length===2?cross.filter(x=>tracks.every(k=>x.tracks.includes(k))):[];
      const cuts=[prev,t,...allowed.flatMap(x=>[Math.max(prev,x.from),Math.min(t,x.to)]).filter(x=>x>prev&&x<t)].sort((a,b)=>a-b);
      for(let i=0;i+1<cuts.length;i++){
        const a=cuts[i],b=cuts[i+1];if(b<=a||allowed.some(x=>a>=x.from&&b<=x.to))continue;
        const ids=audible.map(x=>x.instance).sort().join('|'),type=tracks.length<audible.length?'DUPLICATE_TRACK':'OVERLAPPING_TRACKS';
        const p=spans.at(-1);
        if(p&&p.to===a&&p.ids===ids&&p.type===type)p.to=b;else spans.push({from:a,to:b,type,ids});
      }
    }
    prev=t;
  }
  for(const e of events){
    required(Number.isFinite(e.ms)&&e.ms>=prev&&e.ms<=endMs,'Unordered trace or event outside window');
    observe(e.ms);
    if(e.bus!=='BGM')continue; // SFX and voice must never be stopped by BGM policy.
    required(typeof e.instance==='string'&&e.instance,'Missing instance ID');
    if(e.op==='start'){
      required(!active.has(e.instance)&&typeof e.track==='string'&&e.track,'Invalid start');
      required(Number.isFinite(e.gain)&&e.gain>=0&&e.gain<=1,'Explicit gain required');
      active.set(e.instance,{instance:e.instance,track:e.track,gain:e.gain});
    }else if(e.op==='stop'){required(active.has(e.instance),'Stop of unknown instance');active.delete(e.instance);}
    else if(e.op==='gain'){required(active.has(e.instance)&&Number.isFinite(e.gain)&&e.gain>=0&&e.gain<=1,'Invalid gain');active.get(e.instance).gain=e.gain;}
    else throw Error('Unknown operation');
  }
  observe(endMs);
  const issues=spans.filter(x=>x.to-x.from>=minOverlapMs).map(({ids,...x})=>({...x,instances:ids.split('|'),durationMs:x.to-x.from}));
  return {status:issues.length?'FAIL':'PASS_TRACE',issues,shorterCandidates:spans.length-issues.length,activeAtEnd:active.size,limitations:'Complete normalized channel trace required; absence of overlap is not a guarantee against PCM underrun or other playback artifacts.'};
}
/** Exact equal consecutive non-silent decoded PCM blocks are only candidates;
 * periodic material and intentional loops must be compared with a reference. */
export function analyzePcmBlocks(blocks,{minRepeats=3,rmsFloor=0.0001}={}){
  required(Array.isArray(blocks)&&Number.isInteger(minRepeats)&&minRepeats>=2&&Number.isFinite(rmsFloor)&&rmsFloor>=0,'Invalid PCM input');
  const candidates=[];let run=null;
  const close=()=>{if(run&&run.count>=minRepeats)candidates.push(run);run=null};
  let prevEnd=null;
  for(const b of blocks){
    required(Number.isFinite(b.from)&&Number.isFinite(b.to)&&b.to>b.from&&sha(b.sha256)&&Number.isFinite(b.rms)&&b.rms>=0,'Invalid PCM block');
    required(prevEnd===null||b.from>=prevEnd,'Overlapping blocks');prevEnd=b.to;
    if(b.rms<=rmsFloor){close();continue;}
    const duration=b.to-b.from;
    if(run&&run.sha256===b.sha256&&run.to===b.from&&Math.abs(duration-run.blockMs)<1e-6){run.to=b.to;run.count++;}
    else{close();run={from:b.from,to:b.to,blockMs:duration,sha256:b.sha256,count:1};}
  }
  close();return {status:blocks.length===0?'MISSING_TRACE':candidates.length?'REVIEW':'PASS_TRACE',candidates};
}
export const ACCENTED_CAPITALS=Object.freeze([['Á','A'],['É','E'],['Í','I'],['Ó','O'],['Ú','U'],['Ñ','N'],['Ü','U']]);
/** Input is measured glyph geometry in native screen pixels, not texture artwork.
 * Body coordinates exclude the diacritic. Actual rendering must include bearings. */
export function analyzeCapitalBaseline(samples){
  const issues=[],seen=new Set();
  for(const [character,base] of ACCENTED_CAPITALS){
    const matches=Array.isArray(samples)?samples.filter(s=>s.character===character):[];
    if(matches.length!==1){issues.push({character,type:'MISSING_OR_DUPLICATE_SAMPLE'});continue;}
    const s=matches[0];seen.add(character);
    if(s.base!==base||!['plainBaseline','accentedBaseline','plainBodyHeight','accentedBodyHeight','plainAdvance','accentedAdvance'].every(k=>Number.isFinite(s[k]))||s.plainBodyHeight<=0||s.accentedBodyHeight<=0||s.plainAdvance<=0||s.accentedAdvance<=0){issues.push({character,type:'INVALID_MEASUREMENT'});continue;}
    const dy=s.accentedBaseline-s.plainBaseline;
    if(dy!==0)issues.push({character,type:'BASELINE_MISMATCH',delta:dy});
    if(s.accentedBodyHeight!==s.plainBodyHeight)issues.push({character,type:'BODY_HEIGHT_MISMATCH'});
    if(s.accentedAdvance!==s.plainAdvance)issues.push({character,type:'ADVANCE_MISMATCH'});
    if(s.diacriticClipped!==false)issues.push({character,type:'DIACRITIC_CLIPPING_OR_UNMEASURED'});
  }
  return {status:issues.length?'FAIL':'PASS_TRACE',measured:seen.size,issues};
}

/** Coverage gate. Every requirement is explicit and missing observations block release.
 * This checks consistency of a supplied manifest, not authenticity of its evidence. */
export function checkCoverage(manifest){
  required(manifest&&typeof manifest==='object','Manifest required');
  const issues=[],covered=[];
  const note=(scope,caseId,reason)=>issues.push({scope,caseId,reason});
  const iso=manifest.iso;
  if(!sha(iso?.sha256))note('ISO','artifact','Missing artifact SHA-256');
  if(iso?.files!==47)note('ISO','inventory','Expected 47 files for documented baseline; investigate differences instead of ignoring');
  const input=Array.isArray(manifest.dlc)?manifest.dlc:[];
  const by=new Map();
  for(const d of input){if(by.has(d.id))note(d.id,'inventory','Duplicate DLC ID');by.set(d.id,d);}
  for(const d of DLC_IDS)if(!sha(by.get(d)?.sha256))note(d,'artifact','Missing DLC SHA-256');
  for(const d of by.keys())if(!DLC_IDS.includes(d))note(d,'inventory','Unexpected DLC ID');
  const list=Array.isArray(manifest.runs)?manifest.runs:[];
  function check(scope,caseId,hash){
    const hits=list.filter(r=>r.scope===scope&&r.caseId===caseId&&r.artifactSha256===hash);
    if(!hits.length){note(scope,caseId,'No evidence for exact artifact');return;}
    // Every observed failure must be resolved, not ignored by selecting a successful run.
    if(hits.some(r=>r.status!=='PASS'||!sha(r.evidenceSha256)||!r.referenceCompared||!r.fullPath)){note(scope,caseId,'Failing, incomplete or unverified observation');return;}
    const checks=caseId==='assembly_names'||caseId==='assembly_sort'||caseId==='item_results'||caseId==='skill_banner'||caseId==='centered_narration'?['outOfBounds','overlaps','clippedGlyphs']:(caseId==='hud_numbers'||caseId==='adell_title')?['outOfBounds','overlaps','unexplainedValues']:caseId==='dialogue_pagination'?['avoidablePages','controlMismatches','clippedGlyphs']:caseId==='language'?['unresolvedTokens']:caseId==='terminology'?['canonicalMismatches']:caseId==='visual_language'?['unreviewedTextAssets','jpEnResidualAssets','unmappedVariants']:[];
    if(hits.some(r=>checks.some(k=>r.checks?.[k]!==0))){note(scope,caseId,'Missing or nonzero measured QA counters: '+checks.join(','));return;}
    if(caseId==='adell_title'&&hits.some(r=>r.numericFieldTrace!==true)){note(scope,caseId,'HUD numeric field origin not traced against reference');return;}
    if(caseId==='visual_language'&&hits.some(r=>r.visualInventoryComplete!==true)){note(scope,caseId,'Graphical text inventory not complete');return;}
    if(caseId==='font_baseline'&&hits.some(r=>analyzeCapitalBaseline(r.glyphSamples).status!=='PASS_TRACE')){note(scope,caseId,'Accented capital baseline/height/advance or clipping failure');return;}
    if(caseId.startsWith('audio_')){
      if(hits.length<3||new Set(hits.map(r=>r.runId)).size<3){note(scope,caseId,'Three distinct runs required');return;}
      for(const r of hits){
        if(!r.bgm||!Array.isArray(r.pcmBlocks)||!r.pcmBlocks.length){note(scope,caseId,'Audio data absent');return;}
        const bgm=analyzeBgm(r.bgm),pcm=analyzePcmBlocks(r.pcmBlocks);
        if(bgm.status!=='PASS_TRACE'||pcm.status!=='PASS_TRACE'){note(scope,caseId,'Detected channel overlap, repeated block candidate or missing audio trace');return;}
      }
    }
    covered.push({scope,caseId,runs:hits.length});
  }
  if(sha(iso?.sha256))for(const id of ISO_CASES)check('ISO',id,iso.sha256);
  for(const d of DLC_IDS){const h=by.get(d)?.sha256;if(sha(h))for(const id of DLC_CASES)check(d,id,h);}
  if(manifest.editorial?.screenedRecords!==7812||manifest.editorial?.unresolvedLanguage!==0||manifest.editorial?.unresolvedWidth!==0||manifest.editorial?.unresolvedPagination!==0)note('ALL','editorial','Incomplete master audit or unresolved findings');
  return {status:issues.length?'BLOCKED':'EVIDENCE_MANIFEST_PASS',requiredCases:ISO_CASES.length+DLC_IDS.length*DLC_CASES.length,covered:covered.length,issues,limitations:'Passing the manifest is not independent execution or certification; retained references, real traces, measured geometry and scene evidence must be independently reviewed.'};
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){
  if(!process.argv[2]){console.error('Usage: node release_gate.mjs evidence.json');process.exit(2);}
  try{const result=checkCoverage(JSON.parse(fs.readFileSync(process.argv[2],'utf8')));console.log(JSON.stringify(result,null,2));if(result.status==='BLOCKED')process.exitCode=1;}
  catch(err){console.error(err.message);process.exitCode=2;}
}
