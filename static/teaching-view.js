/* Views for the second collection. User-supplied labels are text, never markup. */
function lessonTrack(values, {range,focus,alert=[],highlight=[],best,ids,name}={}) {
  if(!values.length)return '<div class="empty-track">空字符串</div>';
  const tiles=values.map((v,j)=>{
    const inWindow=range && range[0]<=j && j<=range[1];
    const isBest=best && best[0]<=j && j<=best[1];
    const kind=[inWindow?'inside':'',isBest?'best':'',focus===j?'cursor':'',
      alert.includes(j)?'hot':'',highlight.includes(j)?'correct':''].join(' ');
    const label=typeof v==='string'? v===' '?'␣': v==='\n'?'↵': v==='\t'?'⇥':v : v;
    const move=ids?' data-motion="tile-'+ids[j]+'"':'';
    return '<div class="unit '+kind+'"><small>'+j+'</small><b'+move+'>'+html(label)+'</b></div>';
  }).join('');
  return (name?'<div class="track-title">'+html(name)+'</div>':'')+'<div class="units">'+tiles+'</div>';
}

function intervalView({sorted,merged,active}){
  const min=sorted[0][0],max=Math.max(...sorted.map(row=>row[1]));
  const at=x=>min===max?50:100*(x-min)/(max-min);
  const section=(label,items,kind)=>{
    const rows=items.map(([l,r],i)=>{
      const hit=kind==='input'?i===active:i===items.length-1;
      const key=kind+'-'+i;
      return '<div class="interval-row '+(hit?'now':'')+'"><span>['+l+', '+r+']</span>'+
        '<div class="rail"><i data-motion="'+key+'" style="left:'+at(l)+'%;width:'+(at(r)-at(l))+'%"></i></div></div>';
    }).join('');
    return '<div class="segments '+kind+'"><div class="track-title">'+label+'</div>'+
      (rows||'<small>还没有已合并区间</small>')+'</div>';
  };
  return '<div class="scale"><span>'+min+'</span><span>数轴</span><span>'+max+'</span></div>'+
    section('输入 · 按起点排序',sorted,'input')+section('已合并',merged,'output');
}

function drawSeriesTwo(f){
  if(f.intervals)return intervalView(f.intervals);
  let content=lessonTrack(f.a,f);
  if(f.counts){
    content+='<div class="track-title">窗口计数 / 目标次数</div><div class="counts">'+
      f.counts.map(([ch,have,total])=>'<span class="'+((p.id===438?have===total:have>=total)?'ok':'')+
        '"><b>'+html(ch)+'</b> '+have+' / '+total+'</span>').join('')+'</div>';
  }
  if(f.queue){
    content+='<div class="track-title">单调队列 · 左侧为队首</div><div class="queue">'+
      (f.queue.map(j=>'<div data-motion="candidate-'+j+'"><small>下标 '+j+'</small><b>'+f.a[j]+'</b></div>').join('')||
       '<small>队列为空</small>')+'</div>';
  }
  for(const track of f.tracks)content+=lessonTrack(track.values,track);
  return content;
}

// Keep element identities across frames, including arrays containing duplicates.
function motionRects(stage){
  const rects=new Map();
  for(const el of stage.querySelectorAll('[data-motion]'))rects.set(el.dataset.motion,el.getBoundingClientRect());
  return rects;
}

function animateMoves(stage,before){
  for(const el of stage.querySelectorAll('[data-motion]')){
    const old=before.get(el.dataset.motion),rect=el.getBoundingClientRect();
    const from=old?{transform:'translate('+(old.left-rect.left)+'px,'+(old.top-rect.top)+'px)',width:old.width+'px'}:
      {opacity:0,transform:'translateY(6px)'};
    el.animate([from,{transform:'translate(0,0)',width:rect.width+'px',opacity:1}],{duration:320,easing:'ease-out'});
  }
}
