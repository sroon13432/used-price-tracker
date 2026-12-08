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

  function chipLabel(c){
    var el=document.querySelector('.chip[data-cat="'+c+'"]');
    return el&&el.dataset.label?el.dataset.label:'전체';
  }
  function apply(){
    var v=(q&&q.value||'').trim().toLowerCase(), n=0;
    cards.forEach(function(c){
      var okCat = cat==='all' || c.dataset.cat===cat;
      var okQ = !v || (c.dataset.key||'').toLowerCase().indexOf(v)>=0;
      var ok = okCat && okQ;
      c.style.display = ok?'':'none';
      if(ok) n++;
    });
    if(empty) empty.style.display = n?'none':'block';
    if(shown) shown.textContent = n;
    if(activecat) activecat.textContent = cat==='all'?'전체 기기':chipLabel(cat);
    if(sort) sortList();
  }
  function sortList(){
    if(!sort||!grid) return;
    var mode=sort.value;
    var arr=cards.slice();
    arr.sort(function(a,b){
      if(mode==='discount') return (parseFloat(b.dataset.discount||'-999'))-(parseFloat(a.dataset.discount||'-999'));
      if(mode==='price') return (parseFloat(a.dataset.price||'0'))-(parseFloat(b.dataset.price||'0'));
      if(mode==='sample') return (parseFloat(b.dataset.sample||'0'))-(parseFloat(a.dataset.sample||'0'));
      if(mode==='name') return (a.dataset.name||'').localeCompare(b.dataset.name||'','ko');
      return (parseFloat(a.dataset.idx||'0'))-(parseFloat(b.dataset.idx||'0'));
    });
    arr.forEach(function(c){ grid.appendChild(c); });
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
    var found=document.querySelector('.chip[data-cat="'+m[1]+'"]');
    if(found){ found.click(); }
  }
  apply();
})();