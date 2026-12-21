/* Each teaching frame records the state at a decision, independent of the
   learner's editor. Line numbers refer to the matching solution in problems.py. */
function seriesTwo(id, args) {
  const [source, k] = args;
  const a = Array.from(source), n = a.length;
  const frames = [];
  const view = {a, stats:{}, groups:[], tracks:[]};
  function step(line, text, result) {
    frames.push(structuredClone({...view, line, text, result}));
  }
  function range(left, right, focus = right) {
    view.range = [left, right];
    view.focus = focus;
  }
  function swap(i,j) {
    [a[i],a[j]]=[a[j],a[i]];
    [view.ids[i],view.ids[j]]=[view.ids[j],view.ids[i]];
  }
  function frequencies(s) {
    const counts = new Map();
    for(const c of s) counts.set(c,(counts.get(c)||0)+1);
    return counts;
  }
  function showCounts(need,have) {
    view.counts = Array.from(need, ([ch,total]) => [ch, have.get(ch)||0, total]);
  }

  if (id === 3) {
    const last=new Map();
    let left=0, best=0, start=0;
    range(0,-1);
    step(7,'窗口从空串开始。蓝色范围表示当前窗口，底部的线标出历史最佳片段。');
    a.forEach((ch,r)=>{
      const prev=last.get(ch)??-1;
      range(left,r);
      view.stats={当前字符:ch,上次位置:prev<0?'未出现':prev,最长:best};
      if(prev>=left){
        view.alert=[prev,r];
        step(10,'窗口内两个位置的字符相同，需要让左端跳过下标 '+prev+'。');
        view.alert=[];
        left=prev+1;
      }
      range(left,r);
      last.set(ch,r);
      if(r-left+1>best){best=r-left+1;start=left}
      view.best=[start,start+best-1];
      view.stats={当前长度:r-left+1,最长:best,最佳片段:a.slice(start,start+best).join('')};
      step(12,prev>=0 && prev<left-1?'上一次出现的位置已在窗口之外，左端保持不动。':
        '这个窗口没有重复字符，比较它的长度与历史最佳长度。');
    });
    range(start,start+best-1,-1);
    view.stats={最长:best,最佳片段:a.slice(start,start+best).join('')};
    step(13,n?'回看最长的无重复连续片段。':'空串没有字符，长度为 0。',best);
  }

  if (id === 438) {
    const need=frequencies(k),have=new Map(),ans=[];
    showCounts(need,have);
    range(0,-1);
    view.stats={目标:k,窗口宽度:k.length};
    step(7,'先统计目标字母的次数。每个计数格显示窗口中已有的数量和所需数量。');
    a.forEach((ch,r)=>{
      have.set(ch,(have.get(ch)||0)+1);
      const l=Math.max(0,r-k.length+1);
      if(r>=k.length){
        const out=a[l-1];
        have.set(out,have.get(out)-1);
      }
      range(l,r);
      showCounts(need,have);
      const match=r-l+1===k.length && view.counts.every(([,v,t])=>v===t);
      if(match)ans.push(l);
      view.stats={目标:k,窗口:a.slice(l,r+1).join(''),起点列表:ans};
      view.best=match?[l,r]:null;
      const shift=l?'移出 '+a[l-1]+'，加入 '+ch+'。':'加入 '+ch+'。';
      step(match?14:13,shift+(match?'每个目标字母的次数都相同，记录下标 '+l+'。':
        r-l+1<k.length?'窗口还没有填满。':'字母次数不同，继续右移一格。'));
    });
    step(15,'所有起点都已检查，重叠片段也分别计数。',ans);
  }

  if (id === 560) {
    const freq=new Map([[0,1]]),prefix=[0];
    let sum=0,ans=0;
    view.tracks=[{name:'前缀和 P · 从空前缀开始',values:prefix}];
    view.mapping='前缀和 → 出现次数';
    view.groups=[...freq];view.stats={目标和:k,累计:0};
    range(0,-1);
    step(6,'先放入 P[0] = 0。这样从数组开头到当前位置的子数组也能被找到。');
    a.forEach((x,i)=>{
      sum+=x;
      const want=sum-k, hits=freq.get(want)||0;
      const matches=prefix.flatMap((v,j)=>v===want?[j]:[]);
      prefix.push(sum);ans+=hits;
      view.tracks[0].highlight=matches;
      view.tracks[0].focus=i+1;
      view.stats={前缀和:sum,查找:want,新增:hits,累计:ans};
      range(hits?matches[0]:0,i);
      step(11,'在旧前缀中查找 '+sum+' − ('+k+') = '+want+'。'+(hits?
        '以下标 '+matches.join('、')+' 为起点，到 '+i+' 结束的区间都符合条件。':'没有匹配的起点。'));
      freq.set(sum,(freq.get(sum)||0)+1);
      view.groups=[...freq];
      step(12,'现在才记录当前前缀。和为 '+sum+' 的前缀已出现 '+freq.get(sum)+' 次。');
    });
    step(13,'每个非空区间在它的右端点处统计一次。',ans);
  }

  if (id === 239) {
    const q=[],ans=[];
    view.queue=q;view.stats={窗口宽度:k,已输出:ans};
    range(0,-1);
    step(7,'队列存放下标。左侧是队首，候选值从大到小排列。');
    a.forEach((x,i)=>{
      range(Math.max(0,i-k+1),i);
      if(q.length && q[0]<=i-k){
        const old=q.shift();
        step(10,'下标 '+old+' 已离开窗口，从队首移出 '+a[old]+'。');
      }
      while(q.length && a[q.at(-1)]<=x){
        const old=q.pop();
        step(12,'新值 '+x+' 不小于队尾的 '+a[old]+'，而且更晚过期。淘汰下标 '+old+'。');
      }
      q.push(i);
      step(13,'将下标 '+i+' 加入队尾。'+(i<k-1?'等窗口填满后再输出。':'队首就是当前窗口的最大值。'));
      if(i>=k-1){
        ans.push(a[q[0]]);
        view.alert=[q[0]];
        step(15,'读取队首下标 '+q[0]+'，本窗口最大值为 '+a[q[0]]+'。');
        view.alert=[];
      }
    });
    step(16,'共得到 '+ans.length+' 个完整窗口的最大值。',ans);
  }

  if (id === 76) {
    const need=frequencies(k),have=new Map();
    let left=0,missing=k.length,best='';
    const update=r=>{
      range(left,r);
      showCounts(need,have);
      view.stats={目标:k,还缺:missing,当前最短:best||'暂无'};
    };
    update(-1);
    step(7,'满足覆盖时允许多出字符。缺少的字符数归零后，尝试从左端收缩。');
    a.forEach((ch,r)=>{
      if((have.get(ch)||0)<(need.get(ch)||0))missing--;
      have.set(ch,(have.get(ch)||0)+1);
      update(r);
      step(13,'右端加入 '+ch+'。'+(missing?'还差 '+missing+' 个字符，继续向右。':'已经覆盖目标，可以尝试缩短。'));
      while(!missing){
        if(!best || r-left+1<best.length){
          best=a.slice(left,r+1).join('');
          view.best=[left,r];update(r);
          step(16,'找到更短的覆盖片段 '+best+'，记下它的边界。');
        }
        const out=a[left++];
        have.set(out,have.get(out)-1);
        if(have.get(out)<(need.get(out)||0))missing++;
        update(r);
        step(20,'左端移除 '+out+'。'+(missing?'覆盖失效，等待右端补齐。':'覆盖仍然成立，继续收缩。'));
      }
    });
    if(best){
      range(...view.best,-1);
      showCounts(need,frequencies(best));
      view.stats={目标:k,还缺:0,最短窗口:best,长度:best.length};
    }
    step(21,best?'回看最短窗口，每个目标字符都达到了要求的次数。':'没有能覆盖目标的窗口，返回空串。',best);
  }

  if (id === 53) {
    let ending=a[0],best=ending,start=0;
    range(0,0);view.best=[0,0];
    view.stats={当前和:ending,最大和:best};
    step(6,'先选第一个数。初始片段不能为空，否则全负数时会错误地返回 0。');
    for(let i=1;i<n;i++){
      const extend=ending+a[i];
      if(ending<0)start=i;
      ending=Math.max(a[i],extend);
      range(start,i);
      if(ending>best){best=ending;view.best=[start,i]}
      view.stats={另起一段:a[i],接上前段:extend,当前和:ending,最大和:best};
      step(10,(start===i?'旧段和为负，从这里重新开始。':'保留前段，接上当前值。')+
        '蓝色为当前段，下划线记录历史最佳段。');
    }
    range(...view.best,-1);
    view.stats={最大和:best,起点:view.best[0],终点:view.best[1]};
    step(11,'所有右端点都已比较，最佳段从下标 '+view.best[0]+' 到 '+view.best[1]+'。',best);
  }

  if (id === 56) {
    const sorted=a.slice().sort(([l1,r1],[l2,r2])=>l1-l2||r1-r2);
    const merged=[];
    view.intervals={sorted,merged,active:-1};
    step(7,'在同一条数轴上按左端点排序。实心端点表示包含该位置。');
    sorted.forEach(([l,r],i)=>{
      view.intervals.active=i;
      const prev=merged.at(-1);
      view.stats={新区间:[l,r],上一段右端:prev?prev[1]:'无'};
      if(!prev || l>prev[1]){
        merged.push([l,r]);
        step(9,prev?'新起点在上一段右侧，两段分离，新增一行。':'把第一段放进结果。');
      }else{
        const old=prev[1];prev[1]=Math.max(old,r);
        step(11,(old===l?'端点相接也有交集。':'两段重叠。')+
          (old===prev[1]?'新区间已经被覆盖。':'把上一段的右端点延伸到 '+r+'。'));
      }
    });
    view.intervals.active=-1;view.stats={原区间:n,合并后:merged.length};
    step(12,'结果区间互不重叠，并覆盖了全部输入。',merged);
  }

  if (id === 189) {
    const move=k%n;
    view.ids=a.map((_,i)=>i);
    view.stats={原步数:k,实际右移:move};
    step(7,'右移 '+n+' 步回到原点。先取余，只需右移 '+move+' 步。');
    if(move){
      function reverse(l,r,line,name){
        range(l,r,-1);view.stats.阶段=name;
        step(line,name+'，从这一段的两端向内交换。');
        while(l<r){
          view.alert=[l,r];
          swap(l,r);
          step(13,'交换下标 '+l+' 与 '+r+' 的元素，继续向中间靠拢。');
          l++;r--;view.alert=[];
        }
      }
      reverse(0,n-1,17,'① 翻转全部');
      reverse(0,move-1,18,'② 翻转前段');
      reverse(move,n-1,19,'③ 翻转后段');
    }
    range(0,n-1,-1);
    step(move?19:9,move?'两段的内部顺序都已恢复，原数组完成轮转。':'步数是长度的整数倍，保留原数组。',a);
  }

  if (id === 238) {
    const ans=Array(n).fill(1);
    view.tracks=[{name:'输出数组 · 先存左积',values:ans}];
    let left=1,right=1;
    step(6,'空区间的乘积为 1。两次扫描都先写入，再乘入当前元素。');
    a.forEach((x,i)=>{
      range(0,i-1,i);ans[i]=left;
      view.tracks[0].focus=i;
      view.stats={方向:'从左向右',左积:left};
      step(9,'下标 '+i+' 左侧的乘积是 '+left+'。先写入它，再将 '+x+' 乘入左积。');
      left*=x;
    });
    view.tracks[0].name='输出数组 · 乘入右积';
    for(let i=n-1;i>=0;i--){
      range(i+1,n-1,i);view.tracks[0].focus=i;
      const prior=ans[i];
      ans[i]*=right;
      view.stats={方向:'从右向左',左积:prior,右积:right};
      step(13,'不含当前值，'+prior+' × '+right+' = '+ans[i]+'。');
      right*=a[i];
    }
    view.focus=-1;view.tracks[0].focus=-1;view.stats={};
    step(15,'两边的乘积已经合在一起，整个过程不需要除法。',ans);
  }

  if (id === 41) {
    view.ids=a.map((_,i)=>i);
    view.tracks=[{name:'每个位置应有的数值',values:a.map((_,j)=>j+1)}];
    const match=()=>{view.tracks[0].highlight=a.flatMap((x,i)=>x===i+1?[i]:[])};
    match();
    step(6,'每个正数 x 对应位置 x − 1。下排标出已归位的数字。');
    for(let i=0;i<n;i++){
      range(i,i);
      while(a[i]>=1 && a[i]<=n){
        const dest=a[i]-1;
        if(a[i]===a[dest]){
          step(11,i===dest?'当前位置已经正确。':'目标位置已有相同数字，停止交换以免死循环。');
          break;
        }
        view.alert=[i,dest];
        swap(i,dest);match();
        step(12,'把 '+a[dest]+' 送到下标 '+dest+'，重新检查换回来的 '+a[i]+'。');
        view.alert=[];
      }
      if(a[i]<1 || a[i]>n)step(8,a[i]+' 不在 1 到 '+n+' 内，跳过。');
    }
    for(let i=0;i<n;i++){
      range(i,i);
      if(a[i]!==i+1){
        step(15,'这里应当放 '+(i+1)+'。这是第一个错位的位置。',i+1);
        break;
      }
      step(14,'下标 '+i+' 的值正确，检查下一个。');
    }
    if(frames.at(-1).result===undefined)step(16,'所有位置都已归位，缺失的是数组长度加一。',n+1);
  }
  return frames;
}
