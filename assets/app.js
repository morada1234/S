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
  var c=document.getElementById('cookie');
  if(c){
    var seen=false; try{seen=localStorage.getItem('ck')==='1'}catch(e){}
    c.hidden=seen;
    c.querySelector('button').onclick=function(){c.hidden=true;try{localStorage.setItem('ck','1')}catch(e){}};
  }
})();
