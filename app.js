(function(){
  var q=document.getElementById('q');
  var sort=document.getElementById('sort');
  var grid=document.querySelector('.grid');
  var cards=grid?[].slice.call(grid.querySelectorAll('.card')):[];
  var chips=[].slice.call(document.querySelectorAll('.chip[data-cat]'));
  var empty=document.getElementById('empty');
  var shown=document.getElementById('shown');
  var activecat=document.getElementById('activecat');
  var cat='all';
  cards.forEach(function(c,i){ c.dataset.idx=i; });

  function label(c){
    var el=null;
    chips.forEach(function(x){
      if(!el && (x.dataset.cat||'').split(',').indexOf(c)>=0) el=x;
    });
    return el&&el.dataset.label?el.dataset.label:'전체';
  }
  function num(c,key,missing){
    var v=parseFloat(c.dataset[key]);
    return isNaN(v)?missing:v;
  }
  function sortList(){
    if(!sort||!grid) return;
    var mode=sort.value, arr=cards.slice();
    arr.sort(function(a,b){
      if(mode==='price') return num(a,'price',Infinity)-num(b,'price',Infinity);
      if(mode==='discount') return num(b,'discount',-Infinity)-num(a,'discount',-Infinity);
      if(mode==='name') return (a.dataset.name||'').localeCompare(b.dataset.name||'','ko');
      return num(a,'idx',0)-num(b,'idx',0);
    });
    arr.forEach(function(c){ grid.appendChild(c); });
  }
  function apply(){
    var v=(q&&q.value||'').trim().toLowerCase(), n=0;
    cards.forEach(function(c){
      var okCat = cat==='all' || cat.split(',').indexOf(c.dataset.cat)>=0;
      var okQ = !v || (c.dataset.key||'').toLowerCase().indexOf(v)>=0;
      var ok = okCat && okQ;
      c.style.display = ok?'':'none';
      if(ok) n++;
    });
    if(empty) empty.style.display = n?'none':'block';
    if(shown) shown.textContent = n;
    if(activecat) activecat.textContent = cat==='all'?'전체':label(cat);
    sortList();
  }
  chips.forEach(function(ch){
    ch.setAttribute('aria-pressed', ch.classList.contains('on')?'true':'false');
    ch.addEventListener('click', function(){
      chips.forEach(function(x){x.classList.remove('on');x.setAttribute('aria-pressed','false');});
      ch.classList.add('on'); ch.setAttribute('aria-pressed','true');
      cat=ch.dataset.cat; apply();
      try{ ch.scrollIntoView({block:'nearest',inline:'center'}); }catch(e){}
    });
  });
  [].slice.call(document.querySelectorAll('.qtag[data-q]')).forEach(function(t){
    t.addEventListener('click', function(){
      if(q){ q.value=t.dataset.q; }
      cat='all';
      chips.forEach(function(x){x.classList.toggle('on', x.dataset.cat==='all');
        x.setAttribute('aria-pressed', x.dataset.cat==='all'?'true':'false');});
      apply();
      var g=document.getElementById('models');
      if(g) g.scrollIntoView({behavior:'smooth',block:'start'});
      if(q) q.focus({preventScroll:true});
    });
  });
  if(q){
    q.addEventListener('input', apply);
    q.addEventListener('keydown', function(e){
      if(e.key==='Enter'){ e.preventDefault();
        var g=document.getElementById('models');
        if(g) g.scrollIntoView({behavior:'smooth',block:'start'});
      }
      if(e.key==='Escape'){ q.value=''; apply(); }
    });
    document.addEventListener('keydown', function(e){
      if(e.key==='/' && document.activeElement!==q){ e.preventDefault(); q.focus(); }
    });
  }
  if(sort) sort.addEventListener('change', apply);
  var m=(location.hash||'').match(/^#cat=([a-z-]+)$/);
  if(m){
    var found=null;
    chips.forEach(function(x){
      if(!found && (x.dataset.cat||'').split(',').indexOf(m[1])>=0) found=x;
    });
    if(found){ found.click(); }
  }
  apply();
})();