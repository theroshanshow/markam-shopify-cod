import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { runInNewContext } from 'node:vm';

const script = readFileSync('index.html','utf8').split('<script>')[1].split('</script>')[0];
new Function(script); // Check syntax for the entire app
const {parse,parseImport,skipSummary,progress,example,phone} = runInNewContext(
  script.split('let orders=')[0]+';({parse,parseImport,skipSummary,progress,example,phone})'
);
const demo = parse(example);
assert.equal(demo.length,3);
const header = example.split('\n')[0];
const row = '#44,"A, ""B""",+91 90000 00000,COD,1200,INR,pending,unfulfilled,';
const read = (...rows) => parse(['\uFEFF'+header,...rows].join('\r\n'));
const valid = read(row,row);
assert.equal(valid.length,1);
assert.equal(valid[0].name,'A, "B"');
assert.equal(valid[0].mobile,'919000000000');
assert.equal(phone('123'),'');
assert.equal(phone('9000000000'),'919000000000');
for (const bad of [row+'2026-01-01',row.replace('pending','paid'),
  row.replace('unfulfilled','fulfilled'),row.replace('COD','Card'),
  row.replace('INR','USD'),row.replace('1200','-2')]) {
  assert.equal(read(bad).length,0);
}
// The first eligible row wins, even if an earlier row with that name was skipped.
const other = id => row.replace('#44', id);
const mixed = parseImport([header,
  row, row.replace('COD','Card'), other('#45').replace('COD','Card').replace('pending','paid'),
  other('#46').replace('unfulfilled','fulfilled')+'2026-01-01',
  other('#47').replace('unfulfilled','fulfilled'), other('#48').replace('pending','paid'),
  other('#49').replace('1200','-1').replace('INR','USD'), other('#50').replace('INR','USD'),
  other(''), other('#45'), other('#45'), ''
].join('\n'));
assert.deepEqual(Array.from(mixed.orders,o=>o.id),['#44','#45']);
assert.deepEqual({...mixed.skipped},{
  duplicate:2, nonCod:1, cancelled:1, fulfillment:1, payment:1, total:1, currency:1, missing:1
});
assert.equal(Object.values(mixed.skipped).reduce((a,b)=>a+b,0)+mixed.orders.length,11);
const summary = skipSummary(mixed.skipped);
assert.match(summary,/9 rows skipped/);
assert.doesNotMatch(summary,/#44|A, "B"|90000|1200/);
assert.equal(skipSummary(parseImport([header,row].join('\n')).skipped),'');
assert.throws(()=>parse('invalid'),/Missing column/);
assert.throws(()=>read('"'),/Unclosed/);
valid[0].status='Confirmed';
assert.deepEqual(parse(progress(valid)),valid);
assert.match(progress([{...valid[0], name:'=2+2'}]),/'=2/);
console.log('All COD data checks passed');
