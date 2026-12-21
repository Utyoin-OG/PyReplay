'use strict';
// Run the application's restore function against synthetic, in-memory records.
// No real browser storage or personal backup files are accessed.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const {isDeepStrictEqual} = require('node:util');
const source = fs.readFileSync(path.join(__dirname, '../static/app.js'), 'utf8');
const start = source.indexOf('function restoreBackup(');
const end = source.indexOf("$('backup').onclick", start);
if (start < 0 || end <= start) throw Error('Cannot locate restoreBackup in app.js');
const backup = require('./preview_merge_fixture.json');
const states = ['未开始','练习中','独立完成','提示后完成','题解后完成','参考后完成','待复习'];
let checks = 0;
let failures = 0;
function check(label, actual, expected) {
  ++checks;
  if (!isDeepStrictEqual(actual, expected)) {
    ++failures;
    console.error(label, 'expected', expected, 'got', actual);
  }
}
function restore(record, overwrite) {
  const memory = new Map([['dark',true], ['sort','id-asc']]);
  if (record) memory.set('1',record);
  const context = {
    states, problems: Object.keys(backup.records).map(id => ({id:Number(id)})),
    key:'', validSorts:['group','id-asc'], sortMode:'id-asc',
    completed:n=>n>=2 && n<=5,
    localStorage:{getItem:k=>memory.has(k)?JSON.stringify(memory.get(k)):null},
    get:(k,fallback)=>memory.get(String(k)) ?? fallback,
    put:(k,v)=>{memory.set(String(k),v);return true;},
    setTheme:()=>{}, $:()=>({})
  };
  const fn = vm.runInNewContext(source.slice(start,end)+'\nrestoreBackup', context);
  fn(backup,overwrite);
  return Object.fromEntries(memory);
}
for (const status of [1,2,3,4,5,6]) {
  const local = {status,code:'# local_1',custom:['[2,7,11,15]','45'],help:3};
  const merged = restore(local,false);
  for (const field of Object.keys(local)) {
    check('default merge / '+states[status]+' / '+field,merged['1'][field],local[field]);
  }
  check('keep theme',merged.dark,true);
  check('keep order',merged.sort,'id-asc');
}
const empty = restore(null,false);
const replaced = restore({status:6,code:'# local_1',custom:['[9,2]','11'],help:3},true);
for (const field of Object.keys(backup.records['1'])) {
  check('empty / '+field, empty['1'][field],backup.records['1'][field]);
  check('overwrite / '+field,replaced['1'][field],backup.records['1'][field]);
}
check('overwrite theme',replaced.dark,false);
check('overwrite order',replaced.sort,'group');
console.log(checks+' checks, '+failures+' failure(s)');
process.exitCode = failures ? 1 : 0;
