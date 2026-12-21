'use strict';

function structureHint(id){
  if([73,48,54,240].includes(id))return '输入等宽二维数组，如 [[1,2],[3,4]]。动画最多 8 × 8。';
  const special={
    160:'依次填写两条独有前缀与共享尾链，不相交时 shared 填 []。',
    141:'pos 是尾节点连回的下标，无环填 -1。',142:'pos 是尾节点连回的下标，无环填 -1。',
    138:'格式 [[值,随机下标],[值,null]]。',23:'每条升序链占一行，如 [[1,3],[2,5]]。',
    146:'操作名和参数按位置一一对应，动画最多 24 次操作。',
    108:'输入严格递增的整数数组，如 [-10,-3,0,5,9]。动画最多 20 项。',
    105:'分别输入不含重复值的前序与中序数组，如 [3,9,20,15,7] 与 [9,3,15,20,7]。动画最多 20 项。',
    230:'root 须为合法二叉搜索树的层序数组，k 在 1 到节点数之间。动画最多 20 个节点。',
    437:'root 用层序数组表示（空位填 null），targetSum 为整数。动画最多 20 个节点。',
    236:'root 按层序输入且值互不相同，p 和 q 填树中两个不同的节点值。动画最多 20 个节点。',
    200:'输入由 "0" 和 "1" 组成的等宽二维数组，如 [["1","0"],["0","1"]]。动画最多 8 × 8。',
    994:'输入由 0（空）、1（新鲜）、2（腐烂）组成的二维数组。动画最多 8 × 8。',
    207:'numCourses 为课程数（动画最多 12），prerequisites 填 [课程, 先修课] 数组，如 [[1,0]]。',
    208:'操作名与参数一一对应，以 Trie 开头，字符串为小写英文字母。动画最多 24 次操作。',
    46:'输入互不相同的整数数组，如 [1,2,3]。动画最多 4 项（练习上限 6 项）。',
    78:'输入互不相同的整数数组，如 [1,2,3]。动画最多 4 项（练习上限 10 项）。',
    17:'输入仅含数字 2–9 的字符串（可直接填 23 或 "23"）。动画最多 3 位。',
    39:'candidates 为无重复正整数数组（动画最多 6 项），target 动画上限 15。',
    22:'输入括号对数 n（1 到 8），动画上限为 3。',
    79:'board 为单字母二维数组（动画最多 6 × 6），word 填双引号字符串如 "SEE"。',
    131:'输入小写英文字符串（可直接填 aab），动画最多 5 位。',
    51:'输入棋盘大小 n（1 到 9），动画上限为 5。',
    35:'nums 为严格升序数组（动画最多 24 项），target 为整数。',
    74:'matrix 按行展开须整体升序（动画最多 8 × 8），target 为整数。',
    34:'nums 为非递减数组（动画最多 24 项），target 为整数。',
    33:'nums 为无重复旋转升序数组（动画最多 24 项），target 为整数。',
    153:'nums 为无重复旋转升序数组（动画最多 24 项）。',
    4:'两个数组均须非递减且不能同时为空，动画各最多 16 项。',
    20:'输入仅含 ()[]{} 的字符串（可直接填 ([{}])），动画最多 24 位。',
    155:'操作名与参数一一对应，以 MinStack 开头，支持 push/pop/top/getMin。动画最多 24 次操作。',
    394:'输入合法编码串如 3[a2[c]]（可直接输入），动画解码长度上限 200。',
    739:'输入 30 到 100 的整数数组，动画最多 20 项。',
    84:'输入非负整数高度数组，动画最多 18 项。',
    215:'nums 为整数数组（动画最多 24 项），k 在 1 到数组长度之间。',
    347:'nums 为整数数组（动画最多 24 项），k 在 1 到不同元素个数之间。',
    295:'操作名与参数一一对应，以 MedianFinder 开头，支持 addNum 和 findMedian。动画最多 24 次操作。',
    121:'输入非负整数价格数组，动画最多 24 项。',
    55:'输入非负整数跳跃数组，动画最多 24 项。',
    45:'输入非负整数跳跃数组且须能到达末尾，动画最多 24 项。',
    763:'输入小写英文字符串（可直接输入），动画最多 24 位。',
    70:'输入楼梯阶数 n（1 到 45），动画上限 15。',
    118:'输入行数 numRows（1 到 30），动画上限 8。',
    198:'输入 0 到 400 的非负整数数组，动画最多 20 项。',
    279:'输入正整数 n（练习上限 2000），动画上限 20。',
    322:'coins 为无重复正整数数组，amount 动画上限 20。',
    139:'s 填双引号小写串如 "leetcode"，wordDict 填单词数组如 ["leet","code"]。',
    300:'输入整数数组，动画最多 20 项。',
    152:'输入 −10 到 10 的整数数组，动画最多 20 项。',
    416:'输入正整数数组，动画最多 12 项且总和不超过 40。',
    32:'输入仅含 ( 和 ) 的字符串（可直接输入），动画最多 24 位。',
    62:'输入网格行数 m 与列数 n，动画均不超过 7。',
    64:'输入非负整数等宽二维数组，动画最多 7 × 7。',
    5:'输入字母或数字字符串（可直接输入），动画最多 24 位。',
    1143:'分别输入两个小写英文字符串（可直接输入），动画各最多 10 位。',
    72:'分别输入两个小写英文字符串（可为空串 ""），动画各最多 10 位。',
    136:'输入恰好一个只出现一次、其余均出现两次的整数数组，动画最多 24 项。',
    169:'输入存在出现次数超过半数元素的整数数组，动画最多 24 项。',
    75:'输入仅含 0、1、2 的整数数组，动画最多 24 项。',
    31:'输入 0 到 100 的整数数组，动画最多 24 项。',
    287:'输入长度为 n + 1、元素在 1..n 且恰有一个重复数的数组，动画最多 20 项。'
  };
  if(special[id])return special[id]+([160,141,142,138,23].includes(id)?'动画合计最多 24 个节点。':'');
  if([94,104,226,101,543,102,98,199,114,124].includes(id))
    return '用层序数组表示二叉树（空位填 null），空树填 []。动画最多 20 个节点。';
  return '用数组表示链表，空链填 []。动画合计最多 24 个节点。';
}

function teachStructure(f){
  const code=f.line?p.answer.split('\n')[f.line-1].split('# ')[0].trim():'';
  const keep=['target','targetSum','ans','row','col','top','bottom','left','right','i','j','x',
    'carry','digit','total','k','n','value','key','depth','best','level','mid','lo','hi',
    'low','high','count','val','idx','left_size','islands','fresh','minutes','taken','course',
    'nxt','ch','found','stack','q','remain','start','end','goal','a_left','a_right','b_left',
    'b_right','h','area','cur','num','repeat','t','cur_h','part','min_price','farthest',
    'steps','c','s','max_end','min_end','prev','best_l','best_r','candidate','votes','p0',
    'p2','slow','fast','med','price','jump','freq'];
  const hide=f.diagram.kind==='backtrack'?['ans','path']:f.diagram.kind==='stack'?['stack','ans']:
    f.diagram.kind==='histogram'?['stack']:f.diagram.kind==='dp1d'?['ans']:
    f.diagram.kind==='greedy'?['ans']:[];
  const stats=Object.entries(f.vars).filter(([key,x])=>
    keep.includes(key) && !hide.includes(key) &&
    (Array.isArray(x)||typeof x==='number'||typeof x==='boolean'||typeof x==='string'));
  if(p.id===23 && f.vars.heap)stats.push(['堆中候选值',f.vars.heap.map(x=>x[0])]);
  return '<div class="over">算法动画　/　'+(selected===3?'自定义':'用例 '+(selected+1))+'</div><h2>'+p.id+'. '+p.name+'</h2>'+
    structureView(f,frames[pos-1])+
    (stats.length?'<div class="stats">'+stats.map(([k,x])=>'<span>'+html(k)+' <b>'+fmt(x)+'</b></span>').join('')+'</div>':'')+
    '<div class="explain">'+html(f.text)+'</div>'+
    (code?'<pre class="line">L'+f.line+'　'+html(code)+'</pre>':'');
}

function structureView(f,prev){
  const d=f.diagram;
  if(d.kind==='matrix')return matrixView(f,prev);
  if(d.kind==='nodes')return linkedView(d,prev?.diagram);
  if(d.kind==='tree')return treeView(d,prev?.diagram);
  if(d.kind==='graph')return graphView(d,prev?.diagram);
  if(d.kind==='trie')return trieView(d,prev?.diagram);
  if(d.kind==='backtrack')return backtrackView(d,prev?.diagram);
  if(d.kind==='board')return boardView(d,prev?.diagram);
  if(d.kind==='bsearch')return bsearchView(d,prev?.diagram);
  if(d.kind==='stack')return stackView(d,prev?.diagram);
  if(d.kind==='minstack')return minstackView(d,prev?.diagram);
  if(d.kind==='histogram')return histogramView(d,prev?.diagram);
  if(d.kind==='heap')return heapView(d,prev?.diagram);
  if(d.kind==='greedy')return greedyView(d,prev?.diagram);
  if(d.kind==='dp1d')return dp1dView(d,prev?.diagram);
  if(d.kind==='dp2d')return dp2dView(d,prev?.diagram);
  if(d.kind==='array_op')return arrayOpView(d,prev?.diagram);
  const op=d.op,items=d.items;
  return '<div class="cache-state"><div class="cache-label"><b>'+
    (op?'第 '+(op[0]+1)+' 步 · '+html(op[1])+'('+op[2].map(html).join(', ')+')':'准备操作')+
    '</b>容量 '+d.capacity+'</div>'+
    (items?'<div class="cache-label"><small>最久未使用</small><small>最近使用</small></div><div class="cache-line">'+
      (items.map(([key,v])=>'<div class="cache-item '+(op&&key===op[2][0]?'pointed':'')+'" data-motion="cache-'+key+'"><small>键 '+key+'</small><b>'+v+'</b></div>').join('')||'<small>空缓存</small>')+'</div>':'')+
    (d.outputs.length?'<div class="track-title">已完成操作的输出</div><code>'+fmt(d.outputs)+'</code>':'')+'</div>';
}

function matrixView(f,prev){
  const d=f.diagram,grid=d.grid,old=prev?.diagram?.grid,v=f.vars;
  if(!grid.length||!grid.every(row=>Array.isArray(row)&&row.length===grid[0].length))return '<pre>'+fmt(grid)+'</pre>';
  const cols=grid[0].length;
  if(!cols)return '<small>空矩阵</small>';
  const path=new Map();
  let row=v.i,col=v.j;
  if(p.id===200||p.id===994){
    if(Number.isInteger(v.nr)&&Number.isInteger(v.nc)){row=v.nr;col=v.nc;}
    else if(Number.isInteger(v.r)&&Number.isInteger(v.c)){row=v.r;col=v.c;}
  }else if(p.id===79||p.id===74){
    if(Number.isInteger(v.r)&&Number.isInteger(v.c)){row=v.r;col=v.c;}
    else if(p.id===74&&Number.isInteger(d.mid)){row=Math.floor(d.mid/cols);col=d.mid%cols;}
  }
  if(tab===3 && p.id===240 && f.result!==undefined && prev){
    row=prev.vars.i;col=prev.vars.j;
  }
  if(tab===3 && p.id===73 && f.line){
    const code=p.answer.split('\n')[f.line-1].trim();
    if(code.startsWith('matrix[0]'))row=0;
    if(code.startsWith('matrix[i][0]')&&!code.includes('matrix[0][j]'))col=0;
  }
  if(p.id===54&&tab===3){
    for(let k=1;k<=pos;k++){
      const {vars,line}=frames[k];
      const match=line && p.answer.split('\n')[line-1].match(/matrix\[(\w+)\]\[(\w+)\]/);
      if(match){
        row=vars[match[1]];col=vars[match[2]];
        path.set(row*cols+col,path.size+1);
      }
    }
  }
  const vis79=new Set((d.visited||[]).map(([r,c])=>r+','+c));
  const label=p.id===54&&tab===3?'角标表示访问次序':
    p.id===240&&tab===3?'灰色为已排除区域':
    p.id===74?'蓝色为二分中点 · 灰色为已排除区域':
    p.id===79?'绿色为当前匹配路径 · 蓝色为当前格':
    p.id===200?'绿色陆地 · 橙色为本步淹没':
    p.id===994?'绿色新鲜 · 橙色腐烂':'橙色为本步改动';
  const htmlGrid=grid.map((values,i)=>values.map((x,j)=>{
    const idx=i*cols+j;
    const display=p.id===79&&x==='#'&&d.origin?d.origin[i][j]:x;
    const changes=p.id!==79&&old && old[i]?.[j]!==x;
    const visited=path.get(idx);
    const inPath79=p.id===79&&vis79.has(i+','+j);
    const excluded=(p.id===240&&tab===3&&(i<row||j>col))||
      (p.id===74&&Number.isInteger(d.left)&&Number.isInteger(d.right)&&(idx<d.left||idx>d.right))||
      (p.id===200&&x==='0'&&!changes)||(p.id===994&&x===0);
    const semantic=(p.id===200&&x==='1')||(p.id===994&&x===1)||inPath79?'passed':
      (p.id===994&&x===2&&!changes)?'rotten':'';
    const current=row===i&&col===j;
    const kind=[semantic,changes?'changed':'',current?'pointed':'',visited?'passed':'',excluded?'excluded':''].join(' ');
    return '<div class="square '+kind+'" title="['+i+', '+j+']"><b>'+html(display)+'</b>'+
      (visited?'<small>'+visited+'</small>':p.id===74?'<small>'+idx+'</small>':'')+'</div>';
  }).join('')).join('');
  let extra='';
  if(p.id===79&&d.word){
    const m=Number.isInteger(d.matched)?d.matched:-1;
    extra='<div class="word-strip"><small>目标单词</small>'+Array.from(d.word).map((ch,idx)=>
      '<span class="'+(idx<m?'passed':idx===m?'pointed':'')+'">'+html(ch)+'</span>').join('')+'</div>';
  }
  return '<div class="cache-label"><small>'+grid.length+' 行 × '+cols+' 列</small><small>'+label+'</small></div>'+
   extra+'<div class="grid-scroll"><div class="matrix" style="--cols:'+cols+'">'+htmlGrid+'</div></div>';
}

function backtrackView(d){
  let top='';
  if(d.items){
    const title=p.id===17?'数字串 digits':p.id===131?'字符串 s':p.id===39?'候选数组 candidates':'候选数组 nums';
    const tiles=d.items.map((x,k)=>{
      const isUsed=d.used&&d.used[k];
      const isExcluded=d.start!=null&&p.id!==131&&k<d.start;
      const inSlice=p.id===131&&d.start!=null&&d.end!=null&&k>=d.start&&k<=d.end;
      const isFocus=d.index===k||(p.id===131&&d.start===k&&d.end==null);
      const cls=[isUsed?'passed':'',isExcluded?'excluded':'',inSlice?'passed':'',isFocus?'pointed':''].join(' ');
      return '<div class="bt-tile '+cls+'"><small>'+k+'</small><b>'+html(x)+'</b></div>';
    }).join('');
    top='<div class="track-title">'+title+(d.remain!=null?' · 剩余目标 '+d.remain:'')+'</div><div class="bt-row">'+tiles+'</div>';
  }else if(p.id===22){
    top='<div class="pin-line"><span>左括号 \'(\' <b>'+(d.left??0)+' / '+d.n+'</b></span><span>右括号 \')\' <b>'+(d.right??0)+' / '+d.n+'</b></span></div>';
  }
  const pathHtml=d.path&&d.path.length?d.path.map((v,i)=>
    '<span class="bt-chip '+(i===d.path.length-1?'pointed':'')+'">'+html(v)+'</span>').join(''):'<small>空路径 []</small>';
  const ansHtml=d.ans&&d.ans.length?d.ans.map((item,i)=>
    '<code class="bt-ans '+(i===d.ans.length-1?'fresh':'')+'">'+fmt(item)+'</code>').join('')+
    (d.total_ans>d.ans.length?'<small>… 共 '+d.total_ans+' 组</small>':''):'<small>尚未收集到完整解</small>';
  return '<div class="bt-panel">'+top+
    '<div class="track-title">当前路径 path</div><div class="bt-row">'+pathHtml+'</div>'+
    '<div class="track-title">已收集答案 ('+(d.total_ans||0)+')</div><div class="bt-ans-list">'+ansHtml+'</div></div>';
}

function boardView(d){
  const n=d.n,queens=d.queens||[];
  const cols=new Set(),d1=new Set(),d2=new Set();
  queens.forEach((c,r)=>{cols.add(c);d1.add(r-c);d2.add(r+c);});
  const cells=[];
  for(let r=0;r<n;r++){
    for(let c=0;c<n;c++){
      const hasQ=r<queens.length&&queens[r]===c;
      const trying=d.row===r&&d.col===c;
      const attacked=!hasQ&&r>=queens.length&&(cols.has(c)||d1.has(r-c)||d2.has(r+c));
      const dark=(r+c)%2===1;
      const cls=[dark?'dark-sq':'',hasQ?'queen':'',trying?'pointed':'',attacked?'attacked':''].join(' ');
      cells.push('<div class="chess-sq '+cls+'" title="['+r+', '+c+']">'+(hasQ?'♛':trying?'·':'')+'</div>');
    }
  }
  return '<div class="cache-label"><small>'+n+' × '+n+' 棋盘 · 阴影为已封锁列/斜线</small><b>已找到 '+d.ans_count+' 组解</b></div>'+
    '<div class="grid-scroll"><div class="chessboard" style="--cols:'+n+'">'+cells.join('')+'</div></div>';
}

function bsearchView(d){
  if(d.dual){
    const renderCut=(label,arr,cut)=>{
      const parts=[];
      for(let k=0;k<=arr.length;k++){
        if(cut===k)parts.push('<div class="bs-cut" title="切分线"></div>');
        if(k<arr.length){
          const leftSide=cut!=null&&k<cut;
          const edge=cut!=null&&(k===cut-1||k===cut);
          parts.push('<div class="bt-tile '+(leftSide?'passed ':'')+(edge?'pointed':'')+'"><small>'+k+'</small><b>'+html(arr[k])+'</b></div>');
        }
      }
      return '<div class="track-title">'+label+(cut!=null?' · 切分位置 '+cut:'')+'</div><div class="bt-row">'+(parts.join('')||'<small>空数组 []</small>')+'</div>';
    };
    return '<div class="bt-panel"><div class="cache-label"><small>蓝色竖线为二分切分 · 绿色为左半部分</small><b>'+(d.i!=null?'i = '+d.i+' · j = '+d.j:'准备切分')+'</b></div>'+
      renderCut('较短数组 a',d.a,d.i)+renderCut('较长数组 b',d.b,d.j)+'</div>';
  }
  const hasRange=Number.isInteger(d.left)&&Number.isInteger(d.right);
  const label=d.goal!=null?'查找阈值 '+d.goal:d.target!=null?'目标值 '+d.target:'寻找最小值';
  const tiles=d.nums.map((v,k)=>{
    const excluded=hasRange&&(k<d.left||k>d.right);
    const isMid=d.mid===k;
    const tags=[];
    if(d.left===k)tags.push('L');
    if(d.mid===k)tags.push('M');
    if(d.right===k)tags.push('R');
    const cls=[excluded?'excluded':'',isMid?'pointed':tags.length?'passed':''].join(' ');
    return '<div class="bs-cell '+cls+'"><small>'+k+'</small><b>'+html(v)+'</b><em>'+tags.join('·')+'</em></div>';
  }).join('');
  return '<div class="bt-panel"><div class="cache-label"><small>灰色为已排除区间 · L=left M=mid R=right</small><b>'+label+'</b></div>'+
    '<div class="bt-row">'+(tiles||'<small>空数组 []</small>')+'</div></div>';
}

function stackView(d){
  const items=d.items.map((v,k)=>{
    const isCur=d.cursor===k;
    const done=d.cursor!=null&&k<d.cursor;
    return '<div class="bt-tile '+(isCur?'pointed':done?'passed':'')+'"><small>'+k+'</small><b>'+html(v)+'</b></div>';
  }).join('');
  const stHtml=d.stack&&d.stack.length?d.stack.map((item,idx)=>{
    const isTop=idx===d.stack.length-1;
    let text=fmt(item);
    if(p.id===739&&Number.isInteger(item)&&d.items[item]!=null)text='#'+item+' ('+d.items[item]+')';
    else if(p.id===394&&Array.isArray(item))text=(item[0]===''?'""':html(item[0]))+' × '+item[1];
    else text=html(typeof item==='string'?item:JSON.stringify(item));
    return '<div class="stack-item '+(isTop?'pointed':'')+'">'+text+'</div>';
  }).join(''):'<small>空栈 []</small>';
  let extra='';
  if(p.id===394&&(d.cur!=null||d.num!=null)){
    extra='<div class="pin-line"><span>当前串 cur <b>'+fmt(d.cur??'')+'</b></span><span>累计倍数 num <b>'+(d.num??0)+'</b></span></div>';
  }
  if(d.ans){
    extra+='<div class="track-title">答案数组 ans</div><div class="bt-row">'+d.ans.map((v,k)=>
      '<div class="bt-tile '+(v>0?'passed':'')+'"><small>'+k+'</small><b>'+html(v)+'</b></div>').join('')+'</div>';
  }
  return '<div class="bt-panel"><div class="track-title">输入序列 · 蓝色为当前扫描位置</div><div class="bt-row">'+items+'</div>'+
    '<div class="cache-label"><small>栈（左为栈底 · 右为栈顶）</small><b>栈深 '+(d.stack?.length||0)+'</b></div>'+
    '<div class="stack-line">'+stHtml+'</div>'+extra+'</div>';
}

function minstackView(d){
  const op=d.op,pairs=d.pairs,single=d.single;
  const label=d.storage==='pairs'?'实际容器：单栈元组 (val, min)':
    d.storage==='dual'?'实际容器：主栈 + 同步最小值栈':
    d.storage==='single'?'实际容器：单栈 self.'+html(single.attr)+'（未检测到独立最小值栈）':
    '使用自定义存储结构，详见下方局部变量';
  let body='';
  if(pairs){
    body='<div class="cache-label"><small>栈底</small><small>栈顶</small></div><div class="cache-line">'+
      (pairs.map(([val,mn],idx)=>'<div class="cache-item '+(idx===pairs.length-1?'pointed':'')+'"><small>min '+mn+'</small><b>'+val+'</b></div>').join('')||'<small>空栈</small>')+'</div>';
  }else if(single){
    body='<div class="cache-label"><small>栈底</small><small>栈顶</small></div><div class="cache-line">'+
      (single.items.map((val,idx)=>'<div class="cache-item '+(idx===single.items.length-1?'pointed':'')+'"><small>#'+idx+'</small><b>'+html(val)+'</b></div>').join('')||'<small>空栈</small>')+'</div>';
  }
  return '<div class="cache-state"><div class="cache-label"><b>'+
    (op?'第 '+(op[0]+1)+' 步 · '+html(op[1])+'('+op[2].map(html).join(', ')+')':'准备操作')+
    '</b>'+label+'</div>'+body+
    (d.outputs&&d.outputs.length?'<div class="track-title">已完成操作的输出</div><code>'+fmt(d.outputs)+'</code>':'')+'</div>';
}

function histogramView(d){
  const hs=d.heights,n=hs.length,max=Math.max(...hs,1);
  const inStack=new Set(d.stack||[]);
  const hasRect=Number.isInteger(d.h)&&Number.isInteger(d.left)&&Number.isInteger(d.cursor)&&d.cursor>d.left+1;
  const rectLeft=hasRect?((d.left+1)*100/n):0;
  const rectWidth=hasRect?((d.cursor-d.left-1)*100/n):0;
  const rectHeight=hasRect?(d.h*80/max):0;
  const barsHtml=hs.map((v,k)=>{
    const cls=[k===d.cursor?'pointed':'',inStack.has(k)?'in-stack':''].join(' ');
    return '<div class="hist-col '+cls+'"><span style="bottom:'+(v*80/max)+'%">'+v+'</span><i style="height:'+(v*80/max)+'%"></i><em>'+k+'</em></div>';
  }).join('');
  const stHtml=(d.stack||[]).map((idx,posIdx)=>{
    const label=idx===-1?'哨兵 -1':idx>=hs.length?'哨兵 0':'#'+idx+' (高 '+hs[idx]+')';
    return '<div class="stack-item '+(posIdx===d.stack.length-1?'pointed':'')+'">'+label+'</div>';
  }).join('');
  return '<div class="bt-panel"><div class="cache-label"><small>蓝色为当前位置 · 橙框为本步结算矩形</small><b>最大面积 '+(d.best??0)+'</b></div>'+
    '<div class="hist-stage">'+(hasRect?'<div class="hist-rect" style="left:'+rectLeft+'%;width:'+rectWidth+'%;height:'+rectHeight+'%"><span>'+d.area+'</span></div>':'')+
    barsHtml+'</div>'+
    '<div class="track-title">单调递增下标栈</div><div class="stack-line">'+(stHtml||'<small>空栈</small>')+'</div></div>';
}

function heapView(d){
  if(d.mode==='median'){
    const op=d.op;
    let body='',subtitle='对顶双堆平衡维护中位数';
    if(d.storage==='list'){
      const arr=d.list_items||[],n=arr.length;
      const midA=n?Math.floor((n-1)/2):-1,midB=n?Math.floor(n/2):-1;
      subtitle='实际容器：'+(d.is_sorted?'有序列表':'列表')+' self.'+html(d.attr||'vals')+(d.total>n?'（仅示前 '+n+' 项）':'');
      body='<div class="track-title">'+(d.is_sorted?'中位数位于蓝色高亮位置':'列表元素')+' ('+n+')</div><div class="bt-row">'+
        (n?arr.map((v,idx)=>{
          const isMid=d.is_sorted&&(idx===midA||idx===midB);
          return '<div class="bt-tile '+(isMid?'pointed':'')+'"><small>'+(isMid?'中位':'#'+idx)+'</small><b>'+html(v)+'</b></div>';
        }).join(''):'<small>空列表 []</small>')+'</div>';
    }else if(d.storage==='heaps'||d.small||d.large){
      const renderHalf=(title,arr,topLabel)=>
        '<div class="heap-box"><div class="track-title">'+title+' ('+(arr?.length||0)+')</div><div class="bt-row">'+
        (arr&&arr.length?arr.map((v,idx)=>'<div class="bt-tile '+(idx===0?'pointed':'')+'"><small>'+(idx===0?topLabel:'#'+idx)+'</small><b>'+html(v)+'</b></div>').join(''):'<small>空堆</small>')+
        '</div></div>';
      body='<div class="dual-heap">'+renderHalf('较小半区 · 大根堆',d.small,'堆顶最大')+renderHalf('较大半区 · 小根堆',d.large,'堆顶最小')+'</div>';
    }else{
      subtitle='当前使用自定义存储结构，详见下方局部变量';
    }
    return '<div class="cache-state"><div class="cache-label"><b>'+
      (op?'第 '+(op[0]+1)+' 步 · '+html(op[1])+'('+op[2].map(html).join(', ')+')':'准备操作')+
      '</b>'+subtitle+'</div>'+body+
      (d.outputs&&d.outputs.length?'<div class="track-title">已完成操作的输出</div><code>'+fmt(d.outputs)+'</code>':'')+'</div>';
  }
  let top='';
  if(d.mode==='freq'&&d.counts){
    top='<div class="track-title">频次表 (数值 → 出现次数)</div><div class="bt-row">'+d.counts.map(([num,freq])=>
      '<div class="bt-tile '+(d.cur_num===num?'pointed':'')+'"><small>次 '+freq+'</small><b>'+html(num)+'</b></div>').join('')+'</div>';
  }else{
    top='<div class="track-title">输入数组 nums</div><div class="bt-row">'+d.items.map((v,k)=>
      '<div class="bt-tile '+(d.cursor===k?'pointed':d.cursor!=null&&k<d.cursor?'passed':'')+'"><small>'+k+'</small><b>'+html(v)+'</b></div>').join('')+'</div>';
  }
  let heapBlock='';
  if(d.has_heap!==false){
    const heapHtml=d.heap&&d.heap.length?d.heap.map((item,idx)=>{
      const isTop=idx===0;
      const body=Array.isArray(item)?'<small>次 '+item[0]+'</small><b>'+html(item[1])+'</b>':'<small>'+(isTop?'堆顶':'#'+idx)+'</small><b>'+html(item)+'</b>';
      return '<div class="bt-tile '+(isTop?'pointed':'passed')+'">'+body+'</div>';
    }).join(''):'<small>空堆 []</small>';
    heapBlock='<div class="cache-label"><small>最小堆（容量上限 k = '+d.k+' · 左侧为堆顶最小值）</small><b>堆大小 '+(d.heap?.length||0)+' / '+d.k+'</b></div>'+
      '<div class="bt-row">'+heapHtml+'</div>';
  }
  return '<div class="bt-panel">'+top+heapBlock+'</div>';
}

function greedyView(d){
  let header='',extra='';
  const tiles=d.items.map((v,k)=>{
    let cls='';
    const tags=[];
    if(p.id===121){
      if(d.min_price===v&&(d.cursor==null||k<=d.cursor))cls='passed';
      if(d.cursor===k){cls='pointed';tags.push('今');}
    }else if(p.id===55||p.id===45){
      if(d.farthest!=null&&k<=d.farthest)cls='passed';
      if(p.id===45&&d.end===k){cls+=' changed';tags.push('界');}
      if(d.cursor===k){cls='pointed';tags.push('i');}
      if(d.farthest===k)tags.push('远');
    }else if(p.id===763){
      if(d.start!=null&&d.end!=null&&k>=d.start&&k<=d.end)cls='passed';
      if(d.cursor===k){cls='pointed';tags.push('i');}
      if(d.end===k)tags.push('末');
    }
    return '<div class="bs-cell '+cls+'"><small>'+k+'</small><b>'+html(v)+'</b><em>'+tags.join('·')+'</em></div>';
  }).join('');
  if(p.id===121)header='<div class="cache-label"><small>历史最低价 '+(d.min_price??'—')+'</small><b>最大利润 '+(d.best??0)+'</b></div>';
  else if(p.id===55)header='<div class="cache-label"><small>绿色为当前可达范围</small><b>最远可达下标 '+(d.farthest??0)+'</b></div>';
  else if(p.id===45)header='<div class="cache-label"><small>橙色为当前跳右边界 · 绿色为最远覆盖</small><b>已跳 '+(d.steps??0)+' 步 · 最远 '+(d.farthest??0)+'</b></div>';
  else{
    header='<div class="cache-label"><small>绿色为当前片段 ['+(d.start??0)+'..'+(d.end??0)+']</small><b>已切 '+(d.ans?.length||0)+' 段</b></div>';
    if(d.ans&&d.ans.length)extra='<div class="track-title">已切分片段长度</div><div class="bt-ans-list">'+d.ans.map(x=>'<code class="bt-ans fresh">'+x+'</code>').join('')+'</div>';
  }
  return '<div class="bt-panel">'+header+'<div class="bt-row">'+tiles+'</div>'+extra+'</div>';
}

function dp1dView(d){
  if(d.mode==='pascal'){
    const rowsHtml=(d.rows||[]).map((row,r)=>
      '<div class="pascal-row">'+row.map((v,c)=>{
        const cur=r===d.i&&c===d.j;
        const parent=d.i!=null&&d.j!=null&&r===d.i-1&&(c===d.j-1||c===d.j);
        return '<div class="bt-tile '+(cur?'pointed':parent?'passed':'')+'"><b>'+html(v)+'</b></div>';
      }).join('')+'</div>').join('');
    return '<div class="bt-panel"><div class="cache-label"><small>绿色为上一行两数 · 蓝色为当前填充格</small><b>已生成 '+(d.rows?.length||0)+' 行</b></div>'+
      '<div class="pascal-stage">'+(rowsHtml||'<small>准备生成杨辉三角</small>')+'</div></div>';
  }
  if(d.mode==='palindrome'){
    const tiles=d.items.map((ch,k)=>{
      const inCur=d.l!=null&&d.r!=null&&k>=d.l&&k<=d.r;
      const inBest=d.best_l!=null&&d.best_r!=null&&k>=d.best_l&&k<=d.best_r;
      const cls=[inBest?'passed':'',inCur?'pointed':''].join(' ');
      const tag=d.l===k&&d.r===k?'L·R':d.l===k?'L':d.r===k?'R':d.i===k?'中':'';
      return '<div class="bs-cell '+cls+'"><small>'+k+'</small><b>'+html(ch)+'</b><em>'+tag+'</em></div>';
    }).join('');
    const bestSub=d.best_sub!=null?d.best_sub:(d.best_l!=null&&d.best_r!=null?d.items.slice(d.best_l,d.best_r+1).join(''):'');
    return '<div class="bt-panel"><div class="cache-label"><small>蓝色为当前中心扩展窗口 · 绿色为历史最长回文</small><b>'+(bestSub?'当前最优 '+fmt(bestSub):'回文扩展')+'</b></div>'+
      '<div class="bt-row">'+tiles+'</div></div>';
  }
  if(d.mode==='product'){
    const tiles=d.items.map((v,k)=>
      '<div class="bt-tile '+(d.i===k?'pointed':d.i!=null&&k<d.i?'passed':'')+'"><small>'+k+'</small><b>'+html(v)+'</b></div>').join('');
    return '<div class="bt-panel"><div class="cache-label"><small>同步维护以当前位置结尾的最大与最小乘积</small><b>最大乘积 '+(d.best??'—')+'</b></div>'+
      '<div class="bt-row">'+tiles+'</div>'+
      '<div class="pin-line"><span>max_end <b>'+(d.max_end??'—')+'</b></span><span>min_end <b>'+(d.min_end??'—')+'</b></span><span>best <b>'+(d.best??'—')+'</b></span></div></div>';
  }
  let top='';
  if(d.items){
    const title=p.id===322?'可选硬币 coins':p.id===139?'输入字符串 s':p.id===32?'括号串 s':'输入数组 nums';
    top='<div class="track-title">'+title+'</div><div class="bt-row">'+d.items.map((v,k)=>
      '<div class="bt-tile '+(d.cursor===k&&p.id!==322?'pointed':'')+'"><small>'+k+'</small><b>'+html(v)+'</b></div>').join('')+'</div>';
  }
  if(d.words){
    top+='<div class="pin-line"><span>词典 <b>'+d.words.map(html).join(' / ')+'</b></span></div>';
  }
  const dpHtml=d.dp?(d.dp.length?d.dp.map((v,k)=>{
    const disp=typeof v==='boolean'?(v?'T':'F'):(d.inf!=null&&v>=d.inf)?'∞':String(v);
    const isCur=d.cur===k,isSrc=d.src===k&&d.src!==d.cur;
    const isGood=(typeof v==='boolean'&&v)||(typeof v==='number'&&v>0&&(d.inf==null||v<d.inf));
    const cls=[isCur?'pointed':isSrc?'changed':isGood?'passed':''].join(' ');
    return '<div class="bt-tile '+cls+'"><small>'+k+'</small><b>'+html(disp)+'</b></div>';
  }).join(''):'<small>空串无状态</small>'):'<small>'+(d.note?html(d.note):'准备初始化 DP 表')+'</small>';
  return '<div class="bt-panel">'+top+
    '<div class="cache-label"><small>'+(d.note?html(d.note):'蓝色为当前更新状态 · 橙色为转移来源')+'</small><b>'+(d.best!=null?'当前最优 '+d.best:'DP 状态表')+'</b></div>'+
    '<div class="bt-row">'+dpHtml+'</div></div>';
}

function dp2dView(d,last){
  const grid=d.grid;
  if(!grid)return '<div class="explain">准备初始化二维 DP 表</div>';
  const rows=grid.length,cols=grid[0].length,old=last?.grid;
  const hasLbl=Boolean(d.row_labels&&d.col_labels);
  const totalCols=cols+(hasLbl?1:0);
  const cells=[];
  if(hasLbl){
    cells.push('<div class="dp-hdr"></div>');
    for(let j=0;j<cols;j++){
      const ch=d.col_labels[j]===''?'∅':d.col_labels[j];
      cells.push('<div class="dp-hdr '+(d.j===j?'pointed':'')+'">'+html(ch)+'</div>');
    }
  }
  for(let i=0;i<rows;i++){
    if(hasLbl){
      const ch=d.row_labels[i]===''?'∅':d.row_labels[i];
      cells.push('<div class="dp-hdr '+(d.i===i?'pointed':'')+'">'+html(ch)+'</div>');
    }
    for(let j=0;j<cols;j++){
      const val=grid[i][j];
      const disp=typeof val==='boolean'?(val?'T':'F'):val;
      const cur=d.i===i&&d.j===j;
      const changed=old&&old[i]?.[j]!==val;
      const dep=d.i!=null&&d.j!=null&&((i===d.i-1&&j===d.j)||(i===d.i&&j===d.j-1)||(hasLbl&&i===d.i-1&&j===d.j-1));
      const isTrue=val===true;
      const cls=[cur?'pointed':changed?'changed':(dep||isTrue)?'passed':''].join(' ');
      const sub=d.origin?'<small>+'+d.origin[i][j]+'</small>':'';
      cells.push('<div class="square '+cls+'" title="['+i+', '+j+']"><b>'+html(disp)+'</b>'+sub+'</div>');
    }
  }
  const tailVal=grid[rows-1][cols-1];
  const tailDisp=typeof tailVal==='boolean'?(tailVal?'T':'F'):tailVal;
  return '<div class="cache-label"><small>'+(d.note?html(d.note):rows+' × '+cols+' DP 表 · 绿色为转移依赖格 · 蓝色为当前格')+'</small><b>右下角 '+tailDisp+'</b></div>'+
    '<div class="grid-scroll"><div class="matrix" style="--cols:'+totalCols+'">'+cells.join('')+'</div></div>';
}

function arrayOpView(d,last){
  const old=last?.nums;
  const tiles=d.nums.map((v,k)=>{
    const tags=Object.keys(d.pins||{}).filter(name=>d.pins[name]===k);
    const changed=old&&old[k]!==v;
    const color75=p.id===75?(v===0?'c-red':v===2?'c-blue':''):'';
    const cls=[color75,changed?'changed':tags.length?'pointed':''].join(' ');
    return '<div class="bs-cell '+cls+'"><small>'+k+'</small><b>'+html(v)+'</b><em>'+html(tags.join('·'))+'</em></div>';
  }).join('');
  let info='';
  if(p.id===136&&d.ans!=null){
    const bin=(d.ans<0?'-0b'+(-d.ans).toString(2):'0b'+d.ans.toString(2));
    info='<div class="pin-line"><span>异或累计 ans <b>'+d.ans+'</b></span><span>二进制 <b>'+bin+'</b></span></div>';
  }else if(p.id===169&&d.votes!=null){
    info='<div class="pin-line"><span>当前候选 candidate <b>'+d.candidate+'</b></span><span>净票数 votes <b>'+d.votes+'</b></span></div>';
  }else if(p.id===287){
    info='<div class="pin-line"><span>按值跳转 i → nums[i]</span>'+(d.pins?.slow!=null?'<span>slow <b>'+d.pins.slow+'</b></span>':'')+(d.pins?.fast!=null?'<span>fast <b>'+d.pins.fast+'</b></span>':'')+'</div>';
  }
  const head=p.id===75?'红(0) · 白(1) · 蓝(2) 三指针原地分区':
    p.id===31?'枢轴交换并原地反转降序后缀':
    p.id===287?'快慢指针把数组视作有向环寻找入口':
    p.id===136?'成对数字按位异或互相抵消':'摩尔投票法在线性时间寻找多数元素';
  return '<div class="bt-panel"><div class="cache-label"><small>'+head+'</small></div>'+
    '<div class="bt-row">'+tiles+'</div>'+info+'</div>';
}

function linkedView(d,last){
  const {nodes,pins,original}=d;
  if(!nodes.length)return '<div class="explain">空链表 · None</div>';
  const heads=nodes.map((_,i)=>i).filter(i=>!nodes.some(n=>n[1]===i));
  const seen=new Set(),parts=[];
  for(const start of [...heads,...nodes.keys()]){
    let i=start;
    const part=[];
    while(nodes[i]&&!seen.has(i)){
      part.push(i);seen.add(i);i=nodes[i][1];
    }
    if(part.length)parts.push(part);
  }
  const named=Object.entries(pins);
  const focus=new Set(named.map(([,j])=>j));
  const copying=p.id===138;
  const rows=copying?[...nodes.keys()]:parts.flat();
  const starts=new Set(copying?[original]:[2,21,23,160].includes(p.id)?parts.map(part=>part[0]):[]);
  const target=j=>j==null?'∅':'#'+j;
  const order=rows.map(i=>{
    const [val,next,random]=nodes[i];
    const changed=last?.nodes?.[i] && (last.nodes[i][1]!==next||last.nodes[i][2]!==random);
    const title='#'+i+'  → '+(next==null?'∅':'#'+next)+(p.id===138?' · random → '+(random==null?'∅':'#'+random):'');
    return '<div class="vertex '+(starts.has(i)?'new-row ':'')+(focus.has(i)?'pointed ':'')+(i>=original?'fresh ':'')+(changed?'changed':'')+
     '" data-node="'+i+'" title="'+title+'"><div data-motion="node-'+i+'"><small>#'+i+'</small><b>'+html(val)+'</b></div>'+
     (copying?'<small class="random-label">⇢ '+target(random)+'</small>':'')+'</div>';
  }).join('');
  const links=nodes.flatMap((node,i)=>{
    const j=node[1];
    const old=last?.nodes[i];
    if(!old)return [];
    const changes=[];
    if(j!==old[1])changes.push('#'+i+' → '+target(j));
    if(copying&&node[2]!==old[2])changes.push('#'+i+' ⇢ '+target(node[2]));
    return changes;
  });
  return '<div class="graph-head"># 编号 · 下方为值　→ next'+(p.id===138?'　⇢ random':'')+(nodes.length>original?'　绿色为新增节点':'')+'</div>'+
    '<div class="graph'+(copying?' copying':'')+'"><svg aria-hidden="true"></svg>'+order+'</div>'+
    '<div class="pin-line">'+named.map(([k,j])=>'<span>'+html(k)+' <b>'+target(j)+'</b></span>').join('')+
     (links.length?'<span class="redirect">改接 '+links.join('，')+'</span>':'')+'</div>'+
    (d.more?'<small>仅显示前 48 个节点</small>':'');
}

function treeView(d,last){
  const {nodes,pins,original}=d;
  if(!nodes.length)return '<div class="explain">'+([105,108].includes(p.id)?'尚未创建节点 · 准备构建二叉树':'空二叉树 · None')+'</div>';
  const hasParent=new Set();
  nodes.forEach(([,l,r])=>{if(l!=null)hasParent.add(l);if(r!=null)hasParent.add(r);});
  const roots=nodes.map((_,i)=>i).filter(i=>!hasParent.has(i));
  const visited=new Set(),coords=new Map(),treeEdges=[],extraEdges=[];
  function layout(u,depth){
    visited.add(u);
    const [,l,r]=nodes[u];
    let L=null,R=null;
    if(l!=null&&nodes[l]){
      if(!visited.has(l)){treeEdges.push([u,l,'L']);L=layout(l,depth+1);}
      else extraEdges.push([u,l]);
    }
    if(r!=null&&nodes[r]){
      if(!visited.has(r)){treeEdges.push([u,r,'R']);R=layout(r,depth+1);}
      else extraEdges.push([u,r]);
    }
    const local=new Map();
    let rootX=0.5,width=1;
    if(L&&R){
      const shift=L.width+0.25;
      L.local.forEach((pt,id)=>local.set(id,pt));
      R.local.forEach(([x,y],id)=>local.set(id,[x+shift,y]));
      rootX=(L.rootX+shift+R.rootX)/2;
      width=shift+R.width;
    }else if(L){
      L.local.forEach((pt,id)=>local.set(id,pt));
      rootX=L.rootX+0.62;
      width=Math.max(L.width,rootX+0.5);
    }else if(R){
      const rawRoot=R.rootX-0.62;
      const pad=rawRoot<0.5?0.5-rawRoot:0;
      R.local.forEach(([x,y],id)=>local.set(id,[x+pad,y]));
      rootX=rawRoot+pad;
      width=R.width+pad;
    }
    local.set(u,[rootX,depth]);
    return {rootX,width,local};
  }
  let offsetX=0,maxDepth=0;
  for(const start of [...roots,...nodes.keys()]){
    if(visited.has(start))continue;
    const part=layout(start,0);
    part.local.forEach(([x,y],id)=>{
      coords.set(id,[x+offsetX,y]);
      if(y>maxDepth)maxDepth=y;
    });
    offsetX+=part.width+0.7;
  }
  const stepX=56,stepY=66,padX=14,padY=18,nw=44,nh=40;
  const totalW=Math.max(180,Math.ceil((offsetX-0.7)*stepX+padX*2));
  const totalH=Math.ceil(maxDepth*stepY+nh+padY*2);
  const posOf=id=>{const [x,y]=coords.get(id);return [padX+x*stepX,padY+y*stepY+nh/2];};
  const named=Object.entries(pins);
  const focus=new Set(named.map(([,j])=>j));
  const target=j=>j==null?'∅':'#'+j;
  const markers=['normal','changed','loop'].map(t=>
    '<marker id="ttip-'+t+'" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto"><polygon class="'+t+'" points="0,0 10,5 0,10"/></marker>').join('');
  const svgEdges=treeEdges.map(([u,v,side])=>{
    const [x1,y1]=posOf(u),[x2,y2]=posOf(v);
    const old=last?.nodes?.[u];
    const isChanged=old && old[side==='L'?1:2]!==v;
    const cls=isChanged?'changed':'normal';
    return '<line class="'+cls+'" x1="'+x1+'" y1="'+(y1+nh/2)+'" x2="'+x2+'" y2="'+(y2-nh/2-1)+'" marker-end="url(#ttip-'+cls+')"/>';
  }).join('')+extraEdges.map(([u,v])=>{
    const [x1,y1]=posOf(u),[x2,y2]=posOf(v);
    const cx=(x1+x2)/2+(y1>y2?-32:32),cy=(y1+y2)/2;
    return '<path class="loop" d="M '+x1+' '+y1+' Q '+cx+' '+cy+' '+x2+' '+y2+'" marker-end="url(#ttip-loop)"/>';
  }).join('');
  const cards=nodes.map(([val,l,r],i)=>{
    if(!coords.has(i))return '';
    const [cx,cy]=posOf(i);
    const changed=last?.nodes?.[i]&&(last.nodes[i][1]!==l||last.nodes[i][2]!==r);
    const title='#'+i+' · 左 → '+target(l)+' · 右 → '+target(r);
    return '<div class="tree-node '+(focus.has(i)?'pointed ':'')+(i>=original?'fresh ':'')+(changed?'changed':'')+
      '" style="left:'+(cx-nw/2)+'px;top:'+(cy-nh/2)+'px" title="'+title+'" data-motion="tnode-'+i+'">'+
      '<small>#'+i+'</small><b>'+html(val)+'</b></div>';
  }).join('');
  const links=nodes.flatMap((node,i)=>{
    const old=last?.nodes?.[i];
    if(!old)return [];
    const ch=[];
    if(node[1]!==old[1])ch.push('#'+i+'.left → '+target(node[1]));
    if(node[2]!==old[2])ch.push('#'+i+'.right → '+target(node[2]));
    return ch;
  });
  return '<div class="graph-head"># 编号 · 下方为值　左斜为 left · 右斜为 right'+(nodes.length>original?'　绿色为新建节点':'')+'</div>'+
    '<div class="tree-scroll"><div class="tree-canvas" style="width:'+totalW+'px;height:'+totalH+'px">'+
    '<svg viewBox="0 0 '+totalW+' '+totalH+'" width="'+totalW+'" height="'+totalH+'" aria-hidden="true"><defs>'+markers+'</defs>'+svgEdges+'</svg>'+
    cards+'</div></div>'+
    '<div class="pin-line">'+named.map(([k,j])=>'<span>'+html(k)+' <b>'+target(j)+'</b></span>').join('')+
    (links.length?'<span class="redirect">改接 '+links.join('，')+'</span>':'')+'</div>'+
    (d.more?'<small>仅显示前 48 个节点</small>':'');
}

function graphView(d,last){
  const {n,edges,indegree,queue,visiting,done,current,neighbor,taken}=d;
  const mode=d.mode||'bfs';
  const W=360,H=n<=2?116:n<=6?210:250,cx=W/2,cy=H/2,r=22;
  const rx=Math.min(138,Math.max(85,n*18)),ry=H/2-38;
  const pts=[];
  for(let i=0;i<n;i++){
    if(n===1)pts.push([cx,cy]);
    else if(n===2)pts.push([cx+(i===0?-78:78),cy]);
    else{
      const ang=-Math.PI/2+(2*Math.PI*i)/n;
      pts.push([cx+rx*Math.cos(ang),cy+ry*Math.sin(ang)]);
    }
  }
  const edgeSet=new Set(edges.map(([u,v])=>u+','+v));
  const markers=['normal','changed','loop'].map(t=>
    '<marker id="gtip-'+t+'" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto"><polygon class="'+t+'" points="0,0 10,5 0,10"/></marker>').join('');
  const svgEdges=edges.map(([u,v])=>{
    const [x1,y1]=pts[u],[x2,y2]=pts[v];
    const active=u===current&&v===neighbor;
    const cls=active?'changed':u===v?'loop':'normal';
    if(u===v){
      return '<path class="'+cls+'" d="M '+(x1+8)+' '+(y1-r)+' c 20 -26 -36 -26 -16 0" marker-end="url(#gtip-'+cls+')"/>';
    }
    const dx=x2-x1,dy=y2-y1,dist=Math.hypot(dx,dy)||1;
    const ux=dx/dist,uy=dy/dist;
    const sx=x1+ux*(r+2),sy=y1+uy*(r+2),ex=x2-ux*(r+4),ey=y2-uy*(r+4);
    if(edgeSet.has(v+','+u)){
      const mx=(sx+ex)/2-uy*18,my=(sy+ey)/2+ux*18;
      return '<path class="'+cls+'" d="M '+sx+' '+sy+' Q '+mx+' '+my+' '+ex+' '+ey+'" marker-end="url(#gtip-'+cls+')"/>';
    }
    return '<line class="'+cls+'" x1="'+sx+'" y1="'+sy+'" x2="'+ex+'" y2="'+ey+'" marker-end="url(#gtip-'+cls+')"/>';
  }).join('');
  const visitSet=new Set(visiting||[]),doneSet=new Set(done||[]);
  const cards=pts.map(([x,y],i)=>{
    const deg=indegree?indegree[i]:null;
    const degChanged=indegree&&last?.indegree&&last.indegree[i]!==deg;
    const inQ=queue&&queue.includes(i);
    const isVisit=mode==='dfs'&&visitSet.has(i);
    const isDone=mode==='dfs'&&doneSet.has(i);
    const cls=[i===current?'pointed':'',(inQ||isDone)?'fresh':'',(degChanged||i===neighbor||isVisit)?'changed':''].join(' ');
    const badge=deg!=null?'<small>度 '+deg+'</small>':isVisit?'<small>访问中</small>':isDone?'<small>已完</small>':'';
    return '<div class="course-node '+cls+'" style="left:'+(x-r)+'px;top:'+(y-r)+'px" title="课程 '+i+(deg!=null?' · 入度 '+deg:isVisit?' · DFS 访问中':isDone?' · DFS 已完成':'')+'">'+
      '<b>'+i+'</b>'+badge+'</div>';
  }).join('');
  const legend=mode==='dfs'?'有向边 b → a　橙色为 DFS 访问中　绿色为已确认无环':
    mode==='bfs'?'有向边 b → a 表示先修 b 再修 a　绿色在队列中　蓝色为当前出队课程':
    '有向边 b → a 表示先修 b 再修 a';
  const footer=mode==='dfs'?
    (visiting?'<span>递归栈中 <b>'+fmt(visiting)+'</b></span>':'')+(done?'<span>已完成 <b>'+done.length+' / '+n+'</b></span>':''):
    (queue?'<span>待修队列 <b>'+fmt(queue)+'</b></span>':'')+(taken!=null?'<span>已修课程 <b>'+taken+' / '+n+'</b></span>':'');
  return '<div class="graph-head">'+legend+'</div>'+
    '<div class="tree-scroll"><div class="tree-canvas course-canvas" style="width:'+W+'px;height:'+H+'px">'+
    '<svg viewBox="0 0 '+W+' '+H+'" width="'+W+'" height="'+H+'" aria-hidden="true"><defs>'+markers+'</defs>'+svgEdges+'</svg>'+
    cards+'</div></div>'+
    (footer?'<div class="pin-line">'+footer+'</div>':'');
}

function trieView(d,last){
  const {op,nodes,current,outputs,more}=d;
  const header='<div class="cache-label"><b>'+
    (op?'第 '+(op[0]+1)+' 步 · '+html(op[1])+'('+op[2].map(x=>fmt(x)).join(', ')+')':'准备操作')+
    '</b>绿色边框表示完整单词结尾</div>';
  let body='<div class="explain">空前缀树 · 等待初始化</div>';
  if(nodes&&nodes.length){
    const kids=nodes.map(()=>[]);
    nodes.forEach(([,pid],i)=>{if(pid!=null&&kids[pid])kids[pid].push(i);});
    const coords=new Map();
    let leafX=0,maxDepth=0;
    function place(u,depth){
      if(depth>maxDepth)maxDepth=depth;
      if(!kids[u].length){
        coords.set(u,[leafX+0.5,depth]);
        leafX+=1;
        return leafX-0.5;
      }
      const xs=kids[u].map(c=>place(c,depth+1));
      const mx=(xs[0]+xs[xs.length-1])/2;
      coords.set(u,[mx,depth]);
      return mx;
    }
    place(0,0);
    const stepX=52,stepY=62,padX=14,padY=16,nw=38,nh=38;
    const totalW=Math.max(180,Math.ceil(Math.max(1,leafX)*stepX+padX*2));
    const totalH=Math.ceil(maxDepth*stepY+nh+padY*2);
    const posOf=i=>{const [x,y]=coords.get(i);return [padX+x*stepX,padY+y*stepY+nh/2];};
    const prevCount=last?.nodes?.length??nodes.length;
    const svgEdges=nodes.map(([,pid],i)=>{
      if(pid==null||!coords.has(i)||!coords.has(pid))return '';
      const [x1,y1]=posOf(pid),[x2,y2]=posOf(i);
      const isNew=i>=prevCount;
      return '<line class="'+(isNew?'changed':'normal')+'" x1="'+x1+'" y1="'+(y1+nh/2)+'" x2="'+x2+'" y2="'+(y2-nh/2)+'"/>';
    }).join('');
    const cards=nodes.map(([ch,pid,isEnd],i)=>{
      if(!coords.has(i))return '';
      const [cx,cy]=posOf(i);
      const isNew=i>=prevCount;
      const cls=[i===current?'pointed':'',isEnd?'word-end':'',isNew?'changed':''].join(' ');
      return '<div class="trie-node '+cls+'" style="left:'+(cx-nw/2)+'px;top:'+(cy-nh/2)+'px" title="'+(i===0?'根节点':'字符 '+ch)+(isEnd?' · 完整单词':'')+'">'+
        '<b>'+html(ch)+'</b>'+(isEnd?'<i>#</i>':'')+'</div>';
    }).join('');
    body='<div class="tree-scroll"><div class="tree-canvas" style="width:'+totalW+'px;height:'+totalH+'px">'+
      '<svg viewBox="0 0 '+totalW+' '+totalH+'" width="'+totalW+'" height="'+totalH+'" aria-hidden="true">'+svgEdges+'</svg>'+
      cards+'</div></div>'+(more?'<small>仅显示前 48 个节点</small>':'');
  }
  return '<div class="cache-state">'+header+body+
    (outputs&&outputs.length?'<div class="track-title">已完成操作的输出</div><code>'+fmt(outputs)+'</code>':'')+'</div>';
}

function drawArrows(stage,d){
  const area=stage.querySelector('.graph');
  if(!area)return;
  const rect=area.getBoundingClientRect(),coords=[];
  for(const node of area.querySelectorAll('[data-node]')){
    const r=node.getBoundingClientRect();
    coords[+node.dataset.node]=[r.left-rect.left+r.width/2,r.top-rect.top+r.height/2,r.height/2];
  }
  const markers=['normal','random','loop'].map(type=>
    '<marker id="tip-'+type+'" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto"><polygon class="'+type+'" points="0,0 10,5 0,10"/></marker>').join('');
  function edge(i,j,random){
    if(j===null || !coords[j])return '';
    const [x,y,h]=coords[i],[u,v,t]=coords[j];
    let path,type=random?'random':'normal';
    if(i===j){
      path='M '+(x+6)+' '+(y-h)+' c 22 -26 -34 -26 -13 0';
      if(!random)type='loop';
    }else if(Math.abs(y-v)<2 && x<u && u-x<100 && !random){
      path='M '+(x+23)+' '+y+' H '+(u-24);
    }else if(Math.abs(y-v)<2){
      const side=random?-1:1,cy=y+side*(h+12+Math.min(30,Math.abs(x-u)/9));
      const offset=random?(x<u?7:-7):0;
      path='M '+(x+offset)+' '+(y+side*h)+' C '+(x+offset)+' '+cy+' '+(u-offset)+' '+cy+' '+(u-offset)+' '+(v+side*(t+1));
      if(!random)type='loop';
    }else{
      const side=v>y?1:-1,gap=random?30:19,mid=y+side*(h+gap);
      const guide=Math.abs(y-v)-h-t>80 ? (u<rect.width/2?4:rect.width-4) : u;
      path='M '+x+' '+(y+side*h)+' V '+mid+' H '+guide+' V '+(v-side*(t+gap))+' H '+u+' V '+(v-side*(t+1));
    }
    return '<path class="'+type+'" marker-end="url(#tip-'+type+')" d="'+path+'"/>';
  }
  area.querySelector('svg').innerHTML='<defs>'+markers+'</defs>'+d.nodes.map(([,j,k],i)=>edge(i,j,false)+edge(i,k,true)).join('');
}
window.addEventListener('resize',()=>{
  if(!$('player').hidden && frames[pos]?.diagram?.kind==='nodes')drawArrows($('frame'),frames[pos].diagram);
});
