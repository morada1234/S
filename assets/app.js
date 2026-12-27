(function(){
  var q=document.getElementById('q'), cards=[].slice.call(document.querySelectorAll('.card'));
  if(q){
    var genre='', empty=document.getElementById('empty');
    var norm=function(s){return s.toLowerCase().trim()};
    var run=function(){
      var v=norm(q.value), n=0;
      cards.forEach(function(c){
        var ok=norm(c.dataset.search).indexOf(v)>-1 && (!genre||c.dataset.genre===genre);
        c.hidden=!ok; if(ok)n++;
      });
      empty.hidden=n>0;
    };
    q.value=new URLSearchParams(location.search).get('q')||'';
    q.addEventListener('input',run);
    document.querySelectorAll('.chips button').forEach(function(b){
      b.addEventListener('click',function(){
        genre=b.dataset.genre;
        document.querySelectorAll('.chips button').forEach(function(x){x.setAttribute('aria-pressed',x===b)});
        run();
      });
    });
    run();
  }
  var tz=''; try{tz=Intl.DateTimeFormat().resolvedOptions().timeZone||''}catch(e){}
  var ask=/^(Europe|Atlantic)\//.test(tz), choice=null;
  try{choice=localStorage.getItem('consent')}catch(e){}
  var loadAds=function(){
    var t=document.getElementById('ads'); if(!t)return;
    t.content.querySelectorAll('script').forEach(function(old){
      var s=document.createElement('script');
      [].forEach.call(old.attributes,function(a){s.setAttribute(a.name,a.value)});
      s.text=old.text; document.body.appendChild(s);
    });
  };
  if(!ask||choice==='1')loadAds();
  var c=document.getElementById('cookie');
  if(c){
    c.hidden=choice!==null;
    if(!ask){c.querySelector('[data-c="1"]').textContent='OK';c.querySelector('[data-c="0"]').remove();}
    c.querySelectorAll('button').forEach(function(b){
      b.onclick=function(){
        c.hidden=true;
        try{localStorage.setItem('consent',b.dataset.c)}catch(e){}
        if(ask&&b.dataset.c==='1')loadAds();
      };
    });
  }
  var r=document.getElementById('reset-consent');
  if(r)r.onclick=function(){try{localStorage.removeItem('consent')}catch(e){} location.reload()};
})();
