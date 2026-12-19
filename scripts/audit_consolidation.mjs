// Read-only project inventory. It only writes its own reports, never deletes.
import {readdir,lstat,mkdir,writeFile} from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const repo=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const out=path.join(repo,'_local/maintenance/consolidacion-20261023');
const files=[],links=[],errors=[],groups=new Map(),stack=[repo];
let folders=0;
while(stack.length){
  const dir=stack.pop();let entries;
  try{entries=await readdir(dir,{withFileTypes:true});}catch(e){errors.push({path:path.relative(repo,dir),code:e.code});continue;}
  for(const item of entries){
    const abs=path.join(dir,item.name),rel=path.relative(repo,abs).split(path.sep).join('/');
    if(abs===out)continue;
    if(item.isSymbolicLink()){links.push(rel);continue;}
    if(item.isDirectory()){folders++;stack.push(abs);continue;}
    try{
      const s=await lstat(abs);if(!s.isFile())continue;
      files.push({path:rel,bytes:s.size,mtime:s.mtime.toISOString()});
      const parts=rel.split('/');
      for(const n of [1,2,3,4]){if(parts.length<n)continue;const key=parts.slice(0,n).join('/');const g=groups.get(key)||{path:key,bytes:0,files:0};g.bytes+=s.size;g.files++;groups.set(key,g);}
    }catch(e){errors.push({path:rel,code:e.code});}
  }
}
const total=files.reduce((n,f)=>n+f.bytes,0);
const candidates=files.filter(f=>/(?:^|\/)(?:tmp|temp|__pycache__|\.cache|\.pytest_cache|\.mypy_cache)(?:\/|$)|\.(?:bak|orig|tmp|log)$|(?:backup|old|anterior|revision|v[0-9]+)(?:[\W_]|$)/i.test(f.path));
const inventory={root:repo,date:'2026-10-23',files:files.length,folders,logicalBytes:total,symlinksNotFollowed:links,errors,
  groups:[...groups.values()].sort((a,b)=>b.bytes-a.bytes),largestFiles:[...files].sort((a,b)=>b.bytes-a.bytes).slice(0,70)};
await mkdir(out,{recursive:true});
await writeFile(path.join(out,'inventory.json'),JSON.stringify(inventory,null,2));
await writeFile(path.join(out,'files.json'),JSON.stringify(files));
await writeFile(path.join(out,'candidates.json'),JSON.stringify(candidates,null,2));
console.log(JSON.stringify({files:files.length,folders,logicalGiB:(total/2**30).toFixed(3),links:links.length,errors,
  topLevel:inventory.groups.filter(g=>!g.path.includes('/')),largestGroups:inventory.groups.filter(g=>g.path.split('/').length===3).slice(0,35),largestFiles:inventory.largestFiles.slice(0,25)},null,2));
