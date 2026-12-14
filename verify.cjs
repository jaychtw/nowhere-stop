const fs=require('fs'),assert=require('node:assert/strict'),THREE={};
const vendor=fs.readFileSync('index.html','utf8').split('<script id="three-r128">')[1].split('</script>')[0];
new Function('module','exports',vendor)({exports:THREE},THREE);
const noop=()=>{},proxy=new Proxy({},{get:()=>noop}),nodes={};
const document={documentElement:{},querySelectorAll:()=>[],createElement:()=>({getContext:()=>new Proxy({createLinearGradient:()=>proxy,createRadialGradient:()=>proxy,measureText:t=>({width:t.length*10})},{get:(o,k)=>o[k]||noop})}),getElementById:id=>nodes[id]??={classList:new Set(['hidden']),style:{},dataset:{},children:[{},{},{}],addEventListener(k,f){this[k]=f}}};
Set.prototype.remove=Set.prototype.delete;Set.prototype.contains=Set.prototype.has;
const window={innerWidth:1440,innerHeight:900,addEventListener:noop},requestAnimationFrame=noop;
THREE.WebGLRenderer=class{shadowMap={};setSize(){}setPixelRatio(){}render(){}};
let now=0,timers=[];
const performance={now:()=>now},setTimeout=(f,ms)=>{let e={t:now+ms,f};timers.push(e);return e},clearTimeout=e=>e.f=noop;
function tick(ms){let end=now+ms;while(timers.sort((a,b)=>a.t-b.t)[0]?.t<=end){let e=timers.shift();now=e.t;e.f()}now=end}
function test(){
 animate(1);nodes['btn-lang'].click();assert.equal(document.documentElement.lang,'zh-TW');nodes['btn-lang'].click();
 startGame();assert.equal(state.activeAnomalies.size,5);assert(state.activeAnomalies.has('drink')&&state.activeAnomalies.has('priority'));tick(6200);assert.equal(state.phase,'blackout');tick(1750);assert.equal(state.phase,'playing');
 const picked=state.activeAnomalies;state.activeAnomalies=new Set(ALL_ANOMALIES);applyAnomalyVisuals();animate(now);
 const views={drink:[1.39,1.56,1.136],priority:[-1.398,1.48,-7.4],back_priority:[1.398,1.48,7.4],intercom:[-1.393,1.38,5.81],sticker:[-1.404,1.32,-.45],marquee:[-1.41,2.18,-4.8],routemap:[1.41,2.18,0],window:[1.472,1.45,-2.4],straps:[.49,1.97,2.42],silhouette:[0,1.6,-9.4]};
 function aim(id){
 const [x,y,z]=views[id];camera.position.set(-Math.sign(x)*.28,1.62,x?z+.38:-7.5);
 camera.lookAt(x,y,z);camera.updateMatrixWorld();checkAimTarget();
 const hit=raycaster.intersectObjects(cabinGroup.children,true).find(h=>h.object.material.visible&&h.object.parent.visible);
 console.log(id,state.hoveredSlotId,hit?.object.userData.slotId||hit?.object.name||hit?.object.geometry.type);
 assert.equal(state.hoveredSlotId,id);if(!['straps','silhouette'].includes(id))assert.equal(hit?.object.userData.slotId,id)
 }
 for(const id of ALL_ANOMALIES)aim(id);
 state.yaw=Math.PI;for(let i=0;i<275;i++){tick(50);animate(now)}assert.equal(state.silhouetteStage,3);
 state.activeAnomalies=picked;applyAnomalyVisuals();
 aim('drink');handleInspectAction();tick(450);assert.equal(state.fixed.size,1);
 aim(ALL_ANOMALIES.find(x=>!picked.has(x)));for(let i=0;i<3;i++){handleInspectAction();tick(350)}assert.equal(state.fixed.size,0);assert.equal(state.strikes,0);
 for(const id of picked){aim(id);handleInspectAction();tick(500)}
 tick(2600);assert.equal(state.phase,'ending');assert(stationGroup.visible);
 for(let i=0;i<60;i++){tick(50);animate(now)}assert.equal(state.doorOpenProgress,1);assert(!elEnding.classList.has('hidden'));
 startGame();tick(8000);assert.equal(state.runCount,2);assert.equal(state.fixed.size,0);assert.equal(state.activeAnomalies.size,5);console.log('PASS');
}
const code=fs.readFileSync('index.html','utf8').split('<script>').pop().split('</script>')[0];
eval(code.split('  })().catch')[0]+'('+test.toString()+')();})()').catch(e=>{console.error(e);process.exitCode=1});
