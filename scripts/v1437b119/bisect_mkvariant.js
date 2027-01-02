// mkvariant.js — build a variant payload set from the REAL engine's Ultra
// payload, keeping or dropping scriptlet rules by name / by argument text.
// usage: node mkvariant.js <srcOutDir> <srcPreset> <dstDir> <variantName> <keep|drop> <pred>...
//   pred: name=<scriptlet name>  |  contains=<text>  (a rule matches when its
//         name equals any name= pred OR any of its args contains a contains= text)
// The variant dir carries <variant>_sj_<host>.js (rebuilt from the filtered
// table) and copies of the css/proc/replay files under the variant's prefix,
// so ultra_sim.js <dstDir> <variantName> <label> runs it unchanged.
const fs = require('fs');
const path = require('path');
const [srcDir, srcPreset, dstDir, name, mode, ...preds] = process.argv.slice(2);
fs.mkdirSync(dstDir, { recursive: true });
const names = preds.filter(p => p.startsWith('name=')).map(p => p.slice(5));
const contains = preds.filter(p => p.startsWith('contains=')).map(p => p.slice(9));
const matches = r => names.includes(r[0]) || r.slice(1).some(a => contains.some(c => String(a).indexOf(c) >= 0));
for (const host of ['www.youtube.com', 'm.youtube.com', 'youtube.com']) {
  const s = fs.readFileSync(path.join(srcDir, srcPreset + '_sj_' + host + '.js'), 'utf8');
  const k = s.indexOf('var R=['), f = s.indexOf('function val(v){');
  const table = new Function('return ' + s.slice(k + 6, f - 2))();   // the table, brackets inclusive
  const kept = table.filter(r => (mode === 'keep') === matches(r));
  console.log(host + ': ' + table.length + ' rules -> ' + kept.length + ' kept');
  // CosmeticDocStart.buildPayload, ported line for line: the variant's REAL device string
function buildPayload(css, proc, scriptlets) {
  let sb = '(function(){try{';
  sb += 'if(window.__boltCosmeticArmed)return;'; sb += 'window.__boltCosmeticArmed=1;';
  if (css) { const safe = css.replace(/\\/g, '\\\\').replace(/'/g, "\\'").replace(/\n/g, '\\n');
    sb += "var d=document,s=d.getElementById('bolt-adcss');if(!s){s=d.createElement('style');s.id='bolt-adcss';(d.head||d.documentElement).appendChild(s);}s.textContent='" + safe + "';"; }
  if (proc) sb += proc; if (scriptlets) sb += scriptlets; sb += '}catch(e){}})();'; return sb;
}
const q = x => "'" + String(x).replace(/\\/g, '\\\\').replace(/'/g, "\\'").replace(/\n/g, '\\n') + "'";
  const out = s.slice(0, k + 6) + '[' + kept.map(r => '[' + r.map(q).join(',') + ']').join(',') + ']' + s.slice(f - 2);
  fs.writeFileSync(path.join(dstDir, name + '_sj_' + host + '.js'), out);
  for (const part of ['css_' + host + '.css', 'proc_' + host + '.js', 'payload_' + host + '.js']) {
    if (part.startsWith('payload_')) continue;   // rebuilt below from the variant's own parts
    fs.copyFileSync(path.join(srcDir, srcPreset + '_' + part), path.join(dstDir, name + '_' + part));
  }
}
fs.copyFileSync(path.join(srcDir, srcPreset + '_replay.tsv'), path.join(dstDir, name + '_replay.tsv'));

for (const host of ['www.youtube.com', 'm.youtube.com', 'youtube.com']) {
  const g = n => fs.existsSync(path.join(dstDir, n)) ? fs.readFileSync(path.join(dstDir, n), 'utf8') : '';
  fs.writeFileSync(path.join(dstDir, name + '_payload_' + host + '.js'),
    buildPayload(g(name + '_css_' + host + '.css'), g(name + '_proc_' + host + '.js'), g(name + '_sj_' + host + '.js')));
}
