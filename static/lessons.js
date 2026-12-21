/* Each step pairs a visual state with a line in the teaching solution.
   Reference lessons never execute a student's file. */
function lesson(id, args) {
  if (![1,49,128,283,11,15,42].includes(id)) return seriesTwo(id,args);
  const [original, target] = args, a = original.slice(), n = a.length, frames = [];
  let pins = {}, stats = {}, groups = [], wet = [], pool = null, marked = [];
  function take(line, text, result) {
    frames.push(structuredClone({line, text, a, pins, stats, groups, wet, pool, marked, result}));
  }
  if (id === 1) {
    const seen = new Map();
    stats = {目标值: target};
    take(6, '从空字典开始。只在左边已经看过的数字中找搭档。');
    for (const [i,x] of a.entries()) {
      const need = target - x;
      pins = {i}; stats = {目标值:target, 当前值:x, 还需要:need};
      take(8, '计算差值，' + target + ' − (' + x + ') = ' + need + '。');
      if (seen.has(need)) {
        const j = seen.get(need);
        pins = {i, 配对:j}; marked=[i,j];
        take(11, '查到 ' + need + ' 在下标 ' + j + '。返回两个不同的下标。', [j,i]);
        return frames;
      }
      seen.set(x,i);
      groups = [...seen].map(([key,pos])=>[key,'下标 '+pos]);
      take(12, '还没有搭档。记下 ' + x + ' 的下标，供后面的数查找。');
    }
    take(13, '遍历结束，没有找到符合条件的数对。', []);
  } else if (id === 49) {
    const map = new Map();
    take(6, '每组用一个排序后的字符串作为标识。');
    for(const [i,word] of a.entries()) {
      const key = [...word].sort().join('');
      pins={当前:i}; marked=[]; stats={原词:word, 排序键:key};
      take(8, '把字母按顺序排好，相同字母出现相同次数就会得到相同的键。');
      const exists = map.has(key);
      if (!exists) map.set(key, []);
      map.get(key).push(word);
      groups = [...map];
      marked = a.map((w,j)=>j<=i && [...w].sort().join('')===key ? j:-1);
      take(10, exists?'键已存在，将原词放入同一组。':'第一次遇见这个键，新建一组并保存原词。');
    }
    take(11, '取出所有分组，重复的词也完整保留。',[...map.values()]);
  } else if (id===128) {
    const values=new Set(a); let best=0;
    a.splice(0,n,...values); stats={最长:0};
    take(6,'去掉重复值。这里按输入首次出现的顺序展示集合，遍历顺序不影响答案。');
    for(const x of values) {
      pins={当前:a.indexOf(x)};marked=[];
      if(values.has(x-1)) {take(10,'存在前驱 '+(x-1)+'，这段序列会从更小的起点开始计算。'); continue}
      let end=x;
      marked=[a.indexOf(x)];stats={起点:x,末尾:x,最长:best};
      take(11,'没有前驱，找到新起点 '+x+'。');
      while(values.has(end+1)){
        end++; marked.push(a.indexOf(end));pins={末尾:a.indexOf(end)};stats.末尾=end;
        take(13,'找到连续的下一项 '+end+'，当前长度为 '+(end-x+1)+'。');
      }
      best=Math.max(best,end-x+1);stats.最长=best;
      take(14,'在 '+(end+1)+' 处断开。将这一段长度与历史最长值比较。');
    }
    take(15,'每段只从起点扩展一次。',best);
  } else if(id===283) {
    let write=0;
    take(6,'写指针标出下一个非零值应该放置的位置。');
    for(let read=0;read<n;read++){
      pins={读:read,写:write};
      if(a[read]===0){take(8,'读到 0，只移动读指针，保留写入位置。');continue}
      take(8,read===write?'当前非零值已在正确位置。':'把 '+a[read]+' 放到下标 '+write+'，零会换到后面。');
      [a[read],a[write]]=[a[write],a[read]];
      marked.push(write++);stats={已排好:write};
      pins={读:read,写:write};
      take(11,'非零数按原顺序排好，写指针向右移动一格。');
    }
    pins={};take(null,'数组已经原地修改，剩余位置都是零。',a);
  } else if(id===11){
    let l=0,r=n-1,best=0,ends=[l,r];
    while(l<r){
      const h=Math.min(a[l],a[r]), area=h*(r-l);
      if(area>best){best=area;ends=[l,r]}
      pool=[l,r,h];pins={左:l,右:r};
      stats={宽度:r-l,水位:h,面积:area,最大:best};
      take(10,'水位由较短的一边决定。宽 '+(r-l)+' × 高 '+h+' = '+area+'。');
      const left=a[l]<=a[r], side=left?'左':'右';
      take(left?12:14,'保留'+side+'边只会让宽度变小，水位又无法更高。因此排除'+side+'端，向内移动。');
      if(left)l++;else r--;
    }
    [l,r]=ends;pool=[l,r,Math.min(a[l],a[r])];pins={左:l,右:r};stats={最大面积:best};
    take(15,'回看最佳的一对边界，下标为 '+l+' 和 '+r+'。',best);
  } else if(id===15){
    a.sort((x,y)=>x-y);const ans=[];
    take(6,'先排序，使左右指针移动时可以判断和的变化方向。');
    for(let i=0;i<n-2;i++){
      const x=a[i];pins={固定:i};stats={固定值:x};
      if(x>0){take(11,'最小的数已经为正，后面三数之和不可能为零。');break}
      if(i && x===a[i-1]){take(13,'这个首项已经枚举过，跳过重复值。');continue}
      let l=i+1,r=n-1;
      while(l<r){
        const sum=x+a[l]+a[r];pins={固定:i,左:l,右:r};stats={固定值:x,三数和:sum};
        if(sum<0){take(18,'和偏小，左指针右移，尝试更大的数。');l++}
        else if(sum>0){take(20,'和偏大，右指针左移，尝试更小的数。');r--}
        else{
          ans.push([x,a[l],a[r]]);groups=ans.map((row,j)=>['第 '+(j+1)+' 组',row]);
          take(22,'三数之和为零，保存这一组。随后越过两侧相同的值以去重。');
          const lo=a[l],hi=a[r];while(l<r && a[l]===lo)l++;while(l<r && a[r]===hi)r--;
        }
      }
    }
    pins={};stats={组合数:ans.length};take(28,'已检查所有可能的不同首项。',ans);
  } else if(id===42){
    let l=0,r=n-1,lm=0,rm=0,water=0;wet=a.map(()=>0);
    while(l<=r){
      lm=Math.max(lm,a[l]);rm=Math.max(rm,a[r]);
      const left=lm<=rm,k=left?l:r,level=Math.min(lm,rm);
      pins={左:l,右:r};stats={左最高:lm,右最高:rm,累计:water};
      take(11,(left?'左':'右')+'侧的最高挡板较低或等高，对侧已有足够高的挡板，能确定这一格的水位。');
      wet[k]=level-a[k];water+=wet[k];stats.累计=water;
      take(left?12:15,'结算下标 '+k+'，水深 '+level+' − '+a[k]+' = '+wet[k]+'。');
      if(left)l++;else r--;
    }
    pins={};take(17,'每个位置都已结算，蓝色区域就是积水。',water);
  }
  return frames;
}
