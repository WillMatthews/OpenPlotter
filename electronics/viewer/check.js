// Run only in the local verification copy of the viewer.
function assert(ok,message){if(!ok)throw Error(message)}
let padCount=0,layerCount=0;
for(const id of Object.keys(DATA)){
  $('boards').value=id;load();
  assert($('parts').options.length===Object.keys(b.parts).length+1,id);
  assert(svg.querySelectorAll('polygon').length===b.zones.filter(z=>z[1]===0).length,id);
  padCount+=svg.querySelectorAll('rect[data-number]:not([data-number=""])').length;
  for(let i=0;i<b.layers.length;i++){
    $('layers').children[i].click();layerCount++;
    assert(layer===i&&svg.querySelectorAll('line').length===b.traces.filter(t=>t[1]===i).length,id);
  }
  if(id.startsWith('paper-'))assert(b.parts.J1.code===''&&b.parts.J1.pads[0][1]==='GND',id);
}
assert(padCount===782&&layerCount===22,'wrong totals');
$('boards').value='motion';load();
$('more').click();assert(view[2]<b.w,'zoom');$('fit').click();
$('fills').click();assert(!svg.querySelector('polygon'),'pours');$('fills').click();
$('find').value='c701341';$('find').oninput();
assert($('parts').options.length===2,'search');
$('parts').value='U1';$('parts').dispatchEvent(new Event('change'));
assert(part==='U1','part lookup');
$('pins').children[11].click();assert(net==='X_STEP','pad lookup');
$('reset').click();assert(!part&&!net,'reset');
select('J7','PAUSE_N');
assert($('matches').textContent.includes('U1 · 7'),'pause input');
document.title='PASS '+padCount+' pads '+layerCount+' layers';
