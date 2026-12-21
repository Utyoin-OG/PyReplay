'use strict';
const $=id=>document.getElementById(id);
const paths={
 download:'M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5',
 moon:'M20 15a9 9 0 0 1-11-11 9 9 0 1 0 11 11Z',
 sun:'M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1 1m12 12 1 1M5 19l1-1M18 6l1-1M17 12a5 5 0 1 0-10 0 5 5 0 0 0 10 0Z',
 code:'m7 7-5 5 5 5m10-10 5 5-5 5M14 4l-4 16',
 folder:'M3 6h7l2 2h9v12H3zM3 11h18',
 reset:'M4 4v6h6M4 10a8 8 0 1 1 1 7',
 play:'M6 4l13 8-13 8z',prev:'M5 5v14m14-14L9 12l10 7z',next:'M19 5v14M5 5l10 7-10 7z',
 terminal:'M4 6l6 6-6 6m9 0h7',file:'M5 3h10l4 4v14H5zM9 12h6m-6 4h4',
 bulb:'M9 17h6c0-4 4-4 4-8a7 7 0 1 0-14 0c0 4 4 4 4 8M10 21h4',
 book:'M3 4h5l4 2 4-2h5v15h-5l-4 2-4-2H3zM12 6v15',
 film:'M3 4h18v16H3zM3 9h18M8 4 6 9m8-5-2 5m8-5-2 5',
 check:'m5 12 4 4L19 6',external:'M14 4h6v6M20 4 10 14m0-9H4v15h15v-6',
 circle:'M21 12a9 9 0 1 0-18 0 9 9 0 0 0 18 0Z',
 replay:'M4 10a8 8 0 1 1 1 7M4 4v6h6m1 0 4 3-4 2z',
 archive:'M3 6h18v4H3zM5 10v9h14v-9M10 14h4'
};
const icon=name=>'<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="'+paths[name]+'"/></svg>';
document.querySelectorAll('[data-icon]').forEach(el=>el.insertAdjacentHTML('afterbegin',icon(el.dataset.icon)));
const html=x=>String(x).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmt=x=>html(JSON.stringify(x));
const chip=x=>'<code>'+html(x)+'</code>';
const tabs=[['题目','file'],['提示','bulb'],['题解','book'],['动画','film'],['答案','code'],['我的回放','replay']];
const states=['未开始','练习中','独立完成','提示后完成','题解后完成','参考后完成','待复习'];
const completed=n=>n>=2&&n<=5;
const key=location.search==='?preview'?'pyreplay.preview.':'pyreplay.v1.';
const get=(name,def)=>{try{return JSON.parse(localStorage.getItem(key+name))??def}catch{return def}};
let notice;
function toast(s){$('toast').hidden=false;$('toast').textContent=s;clearTimeout(notice);notice=setTimeout(()=>$('toast').hidden=true,3200)}
function put(name,v){try{localStorage.setItem(key+name,JSON.stringify(v));return true}catch{toast('浏览器存储不可用，请备份草稿。');return false}}
async function api(url,payload){
 const r=await fetch(url,{headers:{'X-PyReplay':document.querySelector('[name=py-token]').content,'Content-Type':'application/json'},
   ...(payload?{method:'POST',body:JSON.stringify(payload)}:{})});
 const data=await r.json();
 if(!r.ok)throw Error(data.error||'服务已重启，请刷新页面。');
 return data;
}
let problems=[],groups={},files={},p,tab=0,selected=0,record={},trace=null,frames=[],pos=0,timer=null,highlight=null;
let changing=false,busy=false,request=0,lessonRequest=0,sortMode=get('sort','group'),filterText='';
const levelRank={'简单':0,'中等':1,'困难':2};
const validSorts=['group','hot','level-asc','level-desc','id-asc','status'];
if(!validSorts.includes(sortMode))sortMode='group';
const editor=CodeMirror($('cm'),{
 mode:'python',lineNumbers:true,indentUnit:4,tabSize:4,indentWithTabs:false,
 lineWrapping:true,matchBrackets:true,autoCloseBrackets:true,viewportMargin:15,
 extraKeys:{'Ctrl-Enter':()=>run(false),'Cmd-Enter':()=>run(false),
 Tab:cm=>cm.somethingSelected()?cm.indentSelection('add'):cm.replaceSelection('    '),
 'Shift-Tab':cm=>cm.indentSelection('subtract')},
});
editor.getInputField().setAttribute('aria-label','Python 解题代码');
function setTheme(dark){
 document.documentElement.dataset.theme=dark?'dark':'light';
 $('theme').innerHTML=icon(dark?'sun':'moon');
}
setTheme(get('dark',false));
$('theme').onclick=()=>{const dark=document.documentElement.dataset.theme!=='dark';setTheme(dark);put('dark',dark)};
function save(){
 const ok=put(p.id,record);
 $('saved').textContent=ok?(record.code==null?'新草稿':'草稿已保存'):'未保存';
 if($('status'))$('status').value=record.status||0;
}
function setCode(code){
 changing=true;editor.setValue(code);editor.clearHistory();editor.scrollTo(0,0);changing=false;
}
function lineMark(line){
 if(highlight)editor.removeLineClass(highlight,'background','currentLine');
 highlight=null;
 if(line && line<=editor.lineCount()){
  highlight=editor.addLineClass(line-1,'background','currentLine');
  editor.scrollIntoView({line:line-1,ch:0},45);
 }
}
function invalidate(){
 request++;setBusy(false);trace=null;
 $('output').innerHTML='';$('summary').textContent='';
 $('output').parentElement.scrollTop=0;
 if(tab===5)showTab(0);else drawTabs();
 lineMark();
}
editor.on('change',()=>{
 if(changing||!p)return;
 record.code=editor.getValue();
 if(!record.status)record.status=1;
 save();invalidate();list();
});
function buildSections(){
 const q=filterText.trim().toLowerCase();
 const groupById={};
 for(const [g,ids] of Object.entries(groups))for(const id of ids)groupById[id]=g;
 const matches=item=>!q||String(item.id).includes(q)||item.name.toLowerCase().includes(q)||
  (item.slug||'').toLowerCase().includes(q)||(groupById[item.id]||'').toLowerCase().includes(q);
 const pool=problems.filter(matches);
 const byHot=(a,b)=>(b.hot-a.hot)||(a.id-b.id);
 if(sortMode==='group')return Object.entries(groups).map(([title,ids])=>[title,ids.map(id=>problems.find(v=>v.id===id)).filter(matches)]).filter(([,items])=>items.length);
 if(sortMode==='hot'){
  const sorted=[...pool].sort(byHot);
  return [
   ['超高频必刷 · ≥90',sorted.filter(x=>x.hot>=90)],
   ['高频常考 · 80–89',sorted.filter(x=>x.hot>=80&&x.hot<90)],
   ['经典进阶 · <80',sorted.filter(x=>x.hot<80)]
  ].filter(([,items])=>items.length);
 }
 if(sortMode==='level-asc'||sortMode==='level-desc'){
  const levels=sortMode==='level-asc'?['简单','中等','困难']:['困难','中等','简单'];
  return levels.map(lv=>[lv,pool.filter(x=>x.level===lv).sort(byHot)]).filter(([,items])=>items.length);
 }
 if(sortMode==='status'){
  const statusOf=x=>get(x.id,{}).status||0;
  const todo=pool.filter(x=>statusOf(x)<2).sort((a,b)=>(statusOf(b)-statusOf(a))||byHot(a,b));
  const review=pool.filter(x=>statusOf(x)===6).sort(byHot);
  const done=pool.filter(x=>completed(statusOf(x))).sort(byHot);
  return [['待完成',todo],['待复习',review],['已完成',done]].filter(([,items])=>items.length);
 }
 return pool.length?[['全部题号 · 升序',[...pool].sort((a,b)=>a.id-b.id)]]:[];
}
function updateJump(sections){
 const show=sections.length>1;
 $('jump').hidden=!show;
 if(!show)return;
 const placeholder=sortMode==='group'?'跳到分类…':'跳到分组…';
 $('jump').innerHTML='<option value="">'+placeholder+'</option>'+sections.map(([title,items])=>
  '<option value="'+items[0].id+'">'+html(title)+' · '+items.length+'</option>').join('');
}
function list(){
 const oldScroll=$('list').scrollTop, oldLeft=$('list').scrollLeft;
 const sections=buildSections();
 let count=0,s='';
 for(const item of problems)if(completed(get(item.id,{}).status||0))count++;
 for(const [title,items] of sections){
  s+='<div class="group">'+html(title)+' <small>'+items.length+'</small></div>';
  for(const item of items){
   const id=item.id,status=get(id,{}).status||0;
   const badge=sortMode==='hot'?'<small class="heat" title="面试热度 '+item.hot+'">'+item.hot+'</small>':'';
   s+='<button data-id="'+id+'" class="question '+(id===p.id?'chosen':'')+'" title="'+states[status]+' · 热度 '+item.hot+'"><span class="status s'+status+'">'+icon(completed(status)?'check':'circle')+'</span><span>'+id+'. '+item.name+'</span>'+badge+'<i class="'+item.level+'" aria-label="'+item.level+'"></i></button>';
  }
 }
 updateJump(sections);
 $('done').textContent=count+' / '+problems.length+' 完成';$('progress').style.width=(100*count/problems.length)+'%';
 $('list').innerHTML=s||'<p class="empty-filter">未找到匹配的题目</p>';
 $('list').scrollTop=oldScroll;$('list').scrollLeft=oldLeft;
 $('list').querySelectorAll('button').forEach(el=>el.onclick=()=>openProblem(+el.dataset.id));
}
function openProblem(id){
 stop();p=problems.find(q=>q.id===id)||problems[0];record=get(p.id,{});
 selected=0;trace=null;tab=0;put('recent',p.id);
 setCode(record.code??p.template);
 $('saved').textContent=record.code!=null?'草稿已保存':'新草稿';
 $('load').title=files[p.id]||'载入 VS Code 文件或选择本地文件';
 list();invalidate();cases();showTab(0);
 $('list').querySelector('.chosen')?.scrollIntoView({block:'nearest',inline:'nearest'});
}
function drawTabs(){
 $('tabs').innerHTML=tabs.map(([t,ic],i)=>i===5&&!trace?'':'<button data-tab="'+i+'" class="'+(tab===i?'active':'')+'">'+icon(ic)+t+'</button>').join('');
 $('tabs').querySelectorAll('button').forEach(el=>el.onclick=()=>showTab(+el.dataset.tab));
}
function help(level){
 record.help=Math.max(record.help||0,level);
 if(!record.status)record.status=1;
 save();list();
}
async function showTab(i){
 const task=++lessonRequest;
 stop();lineMark();tab=i;drawTabs();
 $('frame').scrollTop=0;
 const page=$('page'),isPlayer=i===3||i===5;
 page.hidden=isPlayer;$('player').hidden=!isPlayer;page.scrollTop=0;
 if(isPlayer){
  if(i===3){
   const args=readArgs();
   if(p.structure){
    frames=[];
    $('player').hidden=true;page.hidden=false;page.textContent='正在生成教学步骤…';
    try{
      const data=await api('/api/lesson',{id:p.id,args});
      if(task!==lessonRequest)return;
      frames=data.frames;
    }catch(e){
      if(task===lessonRequest)page.textContent='无法演示当前输入。'+e.message;
      return;
    }
    $('player').hidden=false;page.hidden=true;
   }else{
    if(!validAnimation(args)){
     toast('教学动画支持 24 项以内的有效输入，已切换到样例 1。');
     choose(0);return;
    }
    frames=lesson(p.id,args);
   }
   help(4);
  }else frames=trace.frames;
  pos=0;draw();return;
 }
 let title='<div class="title"><h1>'+p.id+'. '+p.name+'</h1><a class="open" href="https://leetcode.cn/problems/'+p.slug+'/" target="_blank" rel="noopener noreferrer" title="在力扣打开" aria-label="在力扣打开">'+icon('external')+'</a></div>';
 if(i===0){
   page.innerHTML=title+'<div class="metas"><span class="meta-level '+p.level+'">'+p.level+'</span><span class="sep">·</span><span class="meta-item">热度 '+p.hot+'</span><span class="sep">·</span><span class="meta-item">Hot 100</span><select id="status" aria-label="学习进度">'+states.map((s,n)=>'<option value="'+n+'" '+((record.status||0)===n?'selected':'')+'>'+s+'</option>').join('')+'</select></div>'+
   p.text.split('\n').map(s=>'<p>'+s.replace(/\b(nums|nums1|nums2|height|heights|strs|target|intervals|root|grid|board|word|word1|word2|text1|text2|wordDict|digits|candidates|temperatures|prices|coins|amount|numRows|preorder|inorder|targetSum|numCourses|prerequisites|prefix|Trie|MinStack|MedianFinder|TreeNode|ListNode|matrix|head|s|p|q|t|k|n|m)\b/g,chip)+'</p>').join('')+
   p.cases.map((c,j)=>'<div class="eg"><div class="caption">示例 '+(j+1)+'</div><div class="box"><div><b>输入</b> '+p.args.map((k,m)=>k+' = '+fmt(c.args[m])).join(', ')+'</div><div><b>输出</b> '+fmt(c.expected)+'</div></div></div>').join('')+
   '<h3>本地练习范围</h3><ul>'+p.limits.map(v=>'<li>'+v+'</li>').join('')+'</ul>';
   $('status').onchange=e=>{record.status=+e.target.value;if(!record.status)record.help=0;save();list()};
 }else if(i===1){
   page.innerHTML=title+'<p class="muted">按需展开提示，随时可以回到编辑器继续尝试。</p>'+p.hints.map((h,n)=>'<details><summary>提示 '+(n+1)+'</summary><p>'+h+'</p></details>').join('');
   page.querySelectorAll('details').forEach(el=>el.ontoggle=()=>{if(el.open)help(3)});
 }else if(i===2){
   help(4);page.innerHTML=title+p.idea.map((s,k)=>'<h3>'+['解题思路','关键步骤','正确性与边界'][k]+'</h3><p>'+s+'</p>').join('')+'<div class="box">'+p.cost+'</div><button id="watch" class="primary">'+icon('film')+'查看算法动画</button>';
   $('watch').onclick=()=>showTab(3);
 }else if(i===4){
   help(5);page.innerHTML=title+'<p class="muted">Python 参考解法 · 不会修改你的草稿</p><div id="answer"></div><p>'+p.cost+'</p><button id="copy">复制参考代码</button>';
   const view=CodeMirror($('answer'),{value:p.answer,readOnly:true,lineNumbers:true,lineWrapping:true,mode:'python',viewportMargin:Infinity});
   view.setSize(null,'auto');
   $('copy').onclick=async()=>{try{await navigator.clipboard.writeText(p.answer);toast('已复制')}catch{toast('请选中代码后按 Ctrl+C')}};
 }
}
function choose(j){
 const player=tab===3;
 selected=j;invalidate();cases();if(player)showTab(3);
}
function stringInput(){return [3,438,76,17,131,20,394,763,32,5,1143,72].includes(p.id)}
function cases(){
 $('cases').innerHTML=['用例 1','用例 2','用例 3','＋ 自定义'].map((label,k)=>'<button class="'+(k===selected?'selected':'')+'">'+label+'</button>').join('');
 $('cases').querySelectorAll('button').forEach((el,k)=>el.onclick=()=>choose(k));
 const fields=selected===3?record.custom||p.cases[0].args.map(v=>JSON.stringify(v)):p.cases[selected].args.map(v=>JSON.stringify(v));
 $('inputs').innerHTML=p.args.map((k,m)=>'<label><span>'+k+' =</span><input aria-label="'+k+'" value="'+html(fields[m])+'" '+(selected===3?'':'readonly')+'></label>').join('')+
 (selected!==3?'<div class="expected">预期输出　<code>'+fmt(p.cases[selected].expected)+'</code></div>':'<div class="muted">'+
 (p.structure?structureHint(p.id):(stringInput()?'可直接输入字符串或使用双引号，最多 500 字符。':p.id===56?'区间格式 [[1,3],[2,4]]。':'使用 JSON 数组，最多 500 项。')+
 '教学动画每栏最多 24 项。')+'<button id="animate">演示此输入</button></div>');
 if(selected===3){
  $('inputs').querySelectorAll('input').forEach(el=>el.oninput=()=>{
   record.custom=Array.from($('inputs').querySelectorAll('input'),e=>e.value);save();invalidate();
   if(tab===3)showTab(0);
  });
  $('animate').onclick=()=>{if(p.structure?readArgs():validAnimation(readArgs()))showTab(3);else toast('请检查输入格式、长度及数据范围。')};
 }
}
function readArgs(){
 try{
  return Array.from($('inputs').querySelectorAll('input'),el=>{
   const value=el.value;
   return stringInput()&&!value.trim().startsWith('"')?value:JSON.parse(value);
  });
 }catch{return null}
}
function validAnimation(args){
 if(stringInput())return args?.every(v=>typeof v==='string' && Array.from(v).length<=24 &&
   (p.id===3 || (p.id===438?/^[a-z]+$/:/^[A-Za-z]+$/).test(v)));
 if(!args||!Array.isArray(args[0]))return false;
 const [a,t]=args;
 if(a.length>24||a.length<({1:2,11:2,15:3,128:0,238:2}[p.id]??1))return false;
 const between=(v,lo,hi)=>Number.isInteger(v)&&v>=lo&&v<=hi;
 if(p.id===56)return a.every(row=>Array.isArray(row)&&row.length===2&&between(row[0],0,10000)&&between(row[1],row[0],10000));
 if(p.id===49)return a.every(v=>typeof v==='string'&&/^[a-z]{0,100}$/.test(v));
 const bounds={1:[-1e9,1e9],560:[-1e7,1e7],239:[1,a.length],189:[0,100000]};
 if(bounds[p.id]&&!between(t,...bounds[p.id]))return false;
 const limit={11:[0,10000],42:[0,100000],560:[-1000,1000],239:[-10000,10000],53:[-10000,10000],238:[-30,30]};
 const int32=[-(2**31),2**31-1];
 if(!a.every(x=>between(x,...(limit[p.id]||int32))))return false;
 if(p.id===238){
   let left=1,right=1;
   const prefix=a.map(x=>{const prior=left;left*=x;return prior});
   if(!between(left,...int32))return false;
   for(let j=a.length-1;j>=0;j--){
     if(!between(prefix[j],...int32)||!between(prefix[j]*right,...int32))return false;
     right*=a[j];
     if(!between(right,...int32))return false;
   }
 }
 return true;
}
function setBusy(on){
 busy=on;$('run').disabled=on;$('all').disabled=on;
}
async function run(all){
 if(busy||!p)return;
 if(!all&&!readArgs()){toast(stringInput()?'请检查字符串的双引号和转义符。':'输入格式错误，请使用 JSON 数组和整数。');return}
 if(editor.getValue().trim()===p.template.trim()){toast('请先编写解法，或点击「本地代码」载入已保存的解法。');return}
 invalidate();const id=request;
 setBusy(true);$('summary').textContent='Python 运行中…';
 try{
  const r=await api('/api/run',{id:p.id,code:editor.getValue(),args:readArgs(),all});
  if(id!==request)return;
  const rows=all?r.results:[r],ok=rows.filter(x=>x.ok).length;
  $('summary').textContent=ok+' / '+rows.length+' 本地测试通过';
  $('output').innerHTML=rows.map((x,k)=>'<div class="result '+(x.ok?'pass':'fail')+'"><b>'+(all?'用例 '+(k+1)+'　':'')+(x.ok?'通过':x.error?'运行错误':'结果不同')+'</b>　'+(x.error?html((x.line?'第 '+x.line+' 行　':'')+x.error):'输出 '+fmt(x.value))+
   (!x.ok||selected===3?'　预期 '+fmt(x.expected):'')+(x.stdout?'<pre>'+html(x.stdout)+'</pre>':'')+'</div>').join('');
  if(all&&ok===rows.length){
    record.status=Math.max(2,record.help||0);save();list();
    if(tab===0)showTab(0);
    $('output').innerHTML+='<div class="muted">已记录「'+states[record.status]+'」。仅验证本地样例，可在题目页调整进度。</div>';
  }
  if(!all&&r.frames?.length){
    trace=r;showTab(5);
    if(r.error){pos=frames.length-1;draw()}
  }else if(rows.find(x=>x.line))lineMark(rows.find(x=>x.line).line);
  $('output').parentElement.scrollTop=$('output').offsetTop-$('output').parentElement.offsetTop;
 }catch(e){if(id===request){$('summary').textContent='未运行';$('output').textContent=e.message;toast(e.message)}}
 finally{if(id===request)setBusy(false)}
}
$('run').onclick=()=>run(false);$('all').onclick=()=>run(true);

function cells(a,pins={},marked=[],old=[]){
 return '<div class="cells">'+(a.map((v,j)=>{
   const tags=Object.keys(pins).filter(k=>pins[k]===j).join('·');
   return '<div class="cell '+(tags?'focus ':'')+(marked.includes(j)?'matched ':'')+(j<old.length&&JSON.stringify(old[j])!==JSON.stringify(v)?'diff':'')+'"><small>'+j+'</small><strong>'+fmt(v)+'</strong>'+(tags?'<em>'+html(tags)+'</em>':'')+'</div>';
 }).join('')||'<small>空数组 []</small>')+'</div>';
}
function bars(f){
 const max=Math.max(...f.a,1),n=f.a.length;
 const [l,r,h]=f.pool||[0,0,0];
 return '<div class="bars">'+(f.pool?'<div class="pool" style="left:'+((l+.5)*100/n)+'%;width:'+((r-l)*100/n)+'%;height:'+(h*80/max)+'%"></div>':'')+
 f.a.map((v,j)=>{
  const pin=Object.keys(f.pins).filter(k=>f.pins[k]===j).join('');
  return '<div class="column '+(pin?'edge':'')+'"><span style="bottom:'+v*80/max+'%">'+v+'</span><i style="height:'+v*80/max+'%"></i><div style="bottom:'+v*80/max+'%;height:'+(f.wet[j]||0)*80/max+'%"></div><em>'+ (pin||j)+'</em></div>';
 }).join('')+'</div>';
}
function pairs(entries){
 return entries.map(([k,v])=>'<div class="pair"><code>'+html(k===''?'""':k)+'</code><span>→</span><code>'+fmt(v)+'</code></div>').join('');
}
function teach(f){
 if(f.diagram)return teachStructure(f);
 const bar=[11,42].includes(p.id);
 const loc=f.line?p.answer.split('\n')[f.line-1].trim():'';
 return '<div class="over">算法动画　/　'+(selected===3?'自定义':'用例 '+(selected+1))+'</div><h2>'+p.id+'. '+p.name+'</h2>'+
  (f.tracks?drawSeriesTwo(f):bar?bars(f):cells(f.a,f.pins,f.marked))+
  '<div class="stats">'+Object.entries(f.stats).map(([k,v])=>'<span>'+k+' <b>'+fmt(v)+'</b></span>').join('')+'</div>'+
  '<div class="explain">'+html(f.text)+'</div>'+
  (f.groups.length?'<h3>'+(f.mapping||(p.id===15?'已找到的组合':'哈希表'))+'</h3>'+pairs(f.groups):'')+
  (loc?'<pre class="line">L'+f.line+'　'+html(loc)+'</pre>':'');
}
function personal(f){
 const prev=frames[pos-1],old=prev?.fn===f.fn?prev.vars:{};
 const changed=Object.keys(f.vars).filter(k=>JSON.stringify(old[k])!==JSON.stringify(f.vars[k]));
 let result='<div class="over">我的回放　/　'+html(f.fn)+'()</div><h2>第 '+f.line+' 行'+(f.exception?' · '+html(f.exception):'')+'</h2><pre class="line">'+html(editor.getLine(f.line-1)?.trim()||'')+'</pre>';
 if(trace.partial)result+='<p>仅保留前 '+frames.length+' 步，已达到记录上限。</p>';
 if(Object.hasOwn(f,'returned'))result+='<div class="result pass">返回值　'+fmt(f.returned)+'</div>';
 if(trace.error&&pos===frames.length-1)result+='<div class="result fail">'+html(trace.error)+'</div>';
 if(f.diagram)result+=structureView(f,prev);
 const scalars=[],objects=[];
 for(const [k,v] of Object.entries(f.vars)){
  if((f.diagram?.kind==='matrix'&&(k==='matrix'||k==='grid'||k==='board'))||
     ((f.diagram?.kind==='nodes'||f.diagram?.kind==='tree')&&Object.hasOwn(f.diagram.pins,k)))continue;
  const name='<b>'+html(k)+'</b>';
  const diff=changed.includes(k)?'diff':'';
  if(Array.isArray(v)||typeof v==='string'&&v.length>1&&v.length<=24){
    const pins={};
    if(!['q','queue','ans','p','t'].includes(k))
      for(const [x,j] of Object.entries(f.vars)){
       if(!/^(i|j|left|right|l|r|mid|read|write|idx|index|dest)$/.test(x))continue;
       if(p.id===238 && (x==='left'||x==='right'))continue;
       if(Number.isInteger(j)&&j>=0&&j<Array.from(v).length)pins[x]=j;
      }
    objects.push('<div class="var '+diff+'">'+name+cells(Array.from(v),pins,[],Array.isArray(old[k])?old[k]:[])+'</div>');
  }else if(v&&typeof v==='object'){
    objects.push('<div class="var '+diff+'">'+name+(pairs(Object.entries(v))||'　{}')+'</div>');
  }else{
    scalars.push('<span class="'+diff+'">'+name+'　'+(diff&&Object.hasOwn(old,k)?fmt(old[k])+' → ':'')+fmt(v)+'</span>');
  }
 }
 result+='<div class="stats">'+scalars.join('')+'</div>'+objects.join('')+
 '<small>浅色底标出变化值，数组下方按常用下标变量名标记位置。长值可能截断。</small>';
 return result;
}
function draw(){
 const f=frames[pos];if(!f)return;
 const stage=$('frame');
 const before=motionRects(stage);
 const old=Array.from(stage.querySelectorAll('.pool,.column div')).map(el=>({height:el.style.height,left:el.style.left,width:el.style.width}));
 stage.innerHTML=tab===3?teach(f):personal(f);
 if(f.diagram?.kind==='nodes')drawArrows(stage,f.diagram);
 if((tab===3 || f.diagram) && !matchMedia('(prefers-reduced-motion: reduce)').matches){
   animateMoves(stage,before);
   stage.querySelectorAll('.pool,.column div').forEach((el,j)=>{
     if(old[j])el.animate([old[j],{height:el.style.height,left:el.style.left,width:el.style.width}],{duration:300,easing:'ease-out'});
   });
 }
 $('final').hidden=f.result===undefined;
 $('final').textContent=f.result===undefined?'':'最终结果　'+JSON.stringify(f.result);
 if(tab===5)lineMark(f.line);
 $('slider').max=frames.length-1;$('slider').value=pos;$('step').textContent=(pos+1)+' / '+frames.length;
 $('prev').disabled=pos===0;$('next').disabled=pos===frames.length-1;
 $('play').textContent=timer?'暂停':pos===frames.length-1?'重播':'播放';
}
function stop(){clearInterval(timer);timer=null}
function play(){
 stop();if(pos===frames.length-1)pos=0;
 if(frames.length>1)timer=setInterval(()=>{pos++;if(pos===frames.length-1)stop();draw()},(tab===3?2100:1100)/Number($('speed').value));
 draw();
}
$('play').onclick=()=>{if(timer){stop();draw()}else play()};
$('speed').onchange=()=>{if(timer)play()};
$('prev').onclick=()=>{stop();pos--;draw()};
$('next').onclick=()=>{stop();pos++;draw()};
$('slider').oninput=e=>{stop();pos=Number(e.target.value);draw()};
window.addEventListener('keydown',e=>{
 if($('player').hidden||$('dialog').open||!frames.length)return;
 const tag=document.activeElement?.tagName;
 if(tag==='INPUT'||tag==='TEXTAREA'||tag==='SELECT'||document.activeElement?.closest('.CodeMirror'))return;
 if(e.key==='ArrowLeft'&&pos>0){e.preventDefault();stop();pos--;draw();}
 else if(e.key==='ArrowRight'&&pos<frames.length-1){e.preventDefault();stop();pos++;draw();}
 else if(e.key===' '){e.preventDefault();if(timer){stop();draw();}else play();}
});
function dialog(title,content,label,action){
 stop();if((tab===3||tab===5)&&frames.length)draw();
 $('dialogTitle').textContent=title;$('fields').innerHTML=content;
 $('warning').textContent='';$('accept').textContent=label;
 $('form').onsubmit=async e=>{
  e.preventDefault();$('accept').disabled=true;
  try{await action();$('dialog').close()}catch(err){$('warning').textContent=err.message}
  finally{$('accept').disabled=false}
 };
 $('dialog').showModal();
}
$('cancel').onclick=()=>$('dialog').close();
$('stopServer').onclick=()=>dialog('停止本地 PyReplay 服务',
 '<p>将关闭后台运行的本地 Python 服务。浏览器草稿与刷题进度已自动保存，不受影响。</p><p class="muted">下次刷题重新启动即可。</p>',
 '停止服务',async()=>{
  await api('/api/shutdown',{});
  $('stopServer').disabled=true;
  toast('本地服务已停止，可直接关闭本标签页。');
 });
$('export').onclick=()=>{
 const link=document.createElement('a');
 link.href=URL.createObjectURL(new Blob([editor.getValue()],{type:'text/plain;charset=utf-8'}));
 link.download=p.id+'.'+p.name+'.草稿.py';
 link.click();
 setTimeout(()=>URL.revokeObjectURL(link.href),30000);
};
function replace(code){
 if(!code?.trim()||code.length>64000)throw Error('文件为空或超过 64000 字符');
 editor.setValue(code);showTab(0);
}
$('reset').onclick=()=>dialog('恢复初始模板','<p>当前草稿将被替换。可在编辑器按 Ctrl+Z 撤销，不影响本地 .py 文件。</p>','恢复模板',()=>replace(p.template));
$('load').onclick=()=>{
 const hasDraft=record.code!=null&&record.code.trim()!==p.template.trim();
 dialog('载入本地 Python 解法',
 '<p>读取 Leetcode 目录中与第 '+p.id+' 题匹配的解法，或选择其他 .py 文件。载入会替换浏览器草稿，不写回源文件。</p><div class="box">'+html(files[p.id]||'尚未匹配文件，可在下方手动选择')+'</div>'+
 (hasDraft?'<p class="draft-warn">当前题目已有浏览器草稿，载入将替换编辑器内容（可在编辑器按 Ctrl+Z 撤销）。</p>':'')+
 '<input type="file" id="upload" accept=".py"><small>仅运行自己信任的代码。子进程拥有本机文件访问权限。</small>',
 '载入代码',async()=>{
   const f=$('upload').files[0];
   if(f&&f.size>64000)throw Error('文件过大');
   const current=p.id;
   const code=f?await f.text():(await api('/api/local/'+current)).code;
   if($('dialog').open && p.id===current)replace(code);
 });
};
function collectBackup(){
 const records={};
 for(const item of problems){
  const rec=get(item.id,null);
  if(rec&&typeof rec==='object'&&Object.keys(rec).length)records[String(item.id)]=rec;
 }
 return {
  app:'PyReplay',schema:1,exportedAt:new Date().toISOString(),
  prefs:{dark:get('dark',false),sort:sortMode,recent:get('recent',1)},
  records
 };
}
function restoreBackup(data,overwrite){
 if(!data||data.app!=='PyReplay'||typeof data.records!=='object'||!data.records)
  throw Error('不是有效的 PyReplay 备份文件');
 const validIds=new Set(problems.map(x=>String(x.id)));
 let imported=0,skipped=0;
 for(const [id,rec] of Object.entries(data.records)){
  if(!validIds.has(id)||!rec||typeof rec!=='object')continue;
  const cur=get(Number(id),{});
  const next={...cur};
  if(rec.code!=null&&typeof rec.code==='string'&&rec.code.length<=64000){
   if(overwrite||cur.code==null)next.code=rec.code;
   else skipped++;
  }
  if(Number.isInteger(rec.status)&&rec.status>=0&&rec.status<states.length){
   if(overwrite||!cur.status)next.status=rec.status;
  }
  if(Number.isInteger(rec.help)&&rec.help>=0){
   if(overwrite||(!cur.help&&!cur.status))next.help=rec.help;
  }
  if(Array.isArray(rec.custom)&&(overwrite||!cur.custom))next.custom=rec.custom;
  if(put(Number(id),next))imported++;
 }
 if(data.prefs&&typeof data.prefs==='object'){
  if(typeof data.prefs.dark==='boolean'&&(overwrite||localStorage.getItem(key+'dark')===null)){
   setTheme(data.prefs.dark);put('dark',data.prefs.dark);
  }
  if(validSorts.includes(data.prefs.sort)&&(overwrite||localStorage.getItem(key+'sort')===null)){
   sortMode=data.prefs.sort;put('sort',sortMode);$('sort').value=sortMode;
  }
 }
 return {imported,skipped};
}
$('backup').onclick=()=>{
 const snap=collectBackup();
 const count=Object.keys(snap.records).length;
 dialog('备份与恢复全部进度',
  '<p>当前存储区共有 <b>'+count+'</b> 题草稿或进度记录（'+html(key.slice(0,-1))+'）。</p>'+
  '<div class="backup-row"><button type="button" id="exportAll" class="primary">导出全部备份 (.json)</button></div>'+
  '<h3>从备份文件恢复</h3><input type="file" id="restoreFile" accept=".json">'+
  '<label class="check-row"><input type="checkbox" id="overwriteDrafts"> 覆盖当前已有的草稿与进度（默认仅补充空白项，保护现有草稿）</label>',
  '恢复备份',async()=>{
   const f=$('restoreFile').files[0];
   if(!f)throw Error('请先选择要恢复的 JSON 备份文件，或点击上方按钮导出。');
   if(f.size>5000000)throw Error('备份文件超过 5 MB 上限');
   let parsed;
   try{parsed=JSON.parse(await f.text())}catch{throw Error('JSON 文件格式错误')}
   const {imported,skipped}=restoreBackup(parsed,$('overwriteDrafts').checked);
   openProblem(p.id);
   toast('已恢复 '+imported+' 题记录'+(skipped?'（保留了 '+skipped+' 题现有草稿）':''));
  });
 $('exportAll').onclick=()=>{
  const blob=new Blob([JSON.stringify(collectBackup(),null,2)],{type:'application/json;charset=utf-8'});
  const link=document.createElement('a');
  const stamp=new Date().toISOString().slice(0,10).replace(/-/g,'');
  link.href=URL.createObjectURL(blob);
  link.download='pyreplay-backup-'+stamp+'.json';
  link.click();
  setTimeout(()=>URL.revokeObjectURL(link.href),30000);
  toast('已导出全部草稿与进度备份');
 };
};
$('import').onclick=()=>dialog('导入 LeetCode 题目',
 '<p>输入题号、题名、力扣链接或 VS Code 题目文件名，在 '+problems.length+' 道离线题中查找。</p><input id="address" placeholder="例如 239 或 https://leetcode.cn/problems/sliding-window-maximum/" required><p class="muted">载入题目后，点击「本地代码」可继续已有解法。</p>',
 '打开题目',()=>{
   const v=$('address').value.trim(),slug=v.match(/^(?:https?:\/\/)?(?:www\.)?leetcode\.(?:cn|com)\/problems\/([^/?#]+)/i)?.[1];
   const id=v.match(/^(?:#|\[)?(\d+)(?:[.\]\s]|$)/)?.[1]||v.match(/@lc\b.*?id=(\d+)/)?.[1];
   const q=problems.find(x=>x.slug===(slug||v)||x.id===Number(id)||x.name===v);
   if(!q)throw Error('暂不支持该题。已收录题号为 '+problems.map(x=>x.id).join('、')+'。');
   openProblem(q.id);
 });
api('/api/start').then(data=>{
 if(!data.groups)throw Error('请先停止旧版服务，再双击启动 PyReplay。');
 problems=data.problems;groups=data.groups;files=data.files;$('version').textContent=data.version;
 $('filter').oninput=e=>{
   filterText=e.target.value;
   $('list').scrollTop=0;$('list').scrollLeft=0;
   list();
 };
 $('sort').value=sortMode;
 $('sort').onchange=e=>{
   sortMode=e.target.value;put('sort',sortMode);
   $('list').scrollTop=0;$('list').scrollLeft=0;
   list();
   $('list').querySelector('.chosen')?.scrollIntoView({block:'nearest',inline:'nearest'});
 };
 $('jump').onchange=e=>{
   const value=e.target.value;
   if(value){
     const item=$('list').querySelector('[data-id="'+value+'"]');
     const anchor=matchMedia('(max-width:1050px)').matches?item:item.previousElementSibling;
     const listEl=$('list');
     listEl.scrollTop+=anchor.getBoundingClientRect().top-listEl.getBoundingClientRect().top;
     listEl.scrollLeft+=anchor.getBoundingClientRect().left-listEl.getBoundingClientRect().left;
     e.target.value='';
   }
 };
 $('coverage').textContent=problems.length+' 题';
 openProblem(get('recent',1));
}).catch(e=>{$('page').textContent='无法加载题单，请刷新或重新启动服务。'+e.message});
