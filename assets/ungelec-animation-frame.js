(()=>{
  const sync=(frame,doc)=>{
    const h=Math.ceil(doc.body.getBoundingClientRect().height)+4;
    if(h>0&&h<3000&&Math.abs((parseFloat(frame.style.height)||0)-h)>1)frame.style.height=h+'px';
  };
  for(const frame of document.querySelectorAll('iframe[data-ungelec-animation]')){
    let timers=[];
    const burst=(ms)=>{
      timers.forEach(clearInterval);timers=[];
      const end=Date.now()+ms;
      const t=setInterval(()=>{
        try{sync(frame,frame.contentDocument);}catch{}
        if(Date.now()>end){clearInterval(t);timers=timers.filter(x=>x!==t);}
      },150);
      timers.push(t);
    };
    const attach=()=>{
      try{const doc=frame.contentDocument;if(!doc?.body)return;
        sync(frame,doc);burst(5000);
        doc.addEventListener('click',()=>burst(3000),{passive:true});
      }catch{}
    };
    frame.addEventListener('load',attach);
    if(frame.contentDocument?.readyState==='complete')attach();
    addEventListener('resize',()=>burst(2000),{passive:true});
  }
})();
