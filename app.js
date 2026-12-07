(function(){
  var q=document.getElementById('q'), chips=document.querySelectorAll('[data-cat]');
  var sort=document.getElementById('sort'), cards=[].slice.call(document.querySelectorAll('.grid .card'));
  var empty=document.getElementById('empty');
  var cat='all';
  function apply(){
    var v=(q&&q.value||'').trim().toLowerCase(), shown=0;
    cards.forEach(function(c){
      var okCat = cat==='all' || c.dataset.cat===cat;
      var okQ = !v || (c.dataset.key||'').toLowerCase().indexOf(v)>=0;
      var ok = okCat && okQ; c.style.display = ok?'':'none'; if(ok) shown++;
    });
    if(empty) empty.style.display = shown?'none':'block';
    if(sort) sortList();
  }
  function sortList(){
    if(!sort) return;
    var g=document.querySelector('.grid'), mode=sort.value;
    var arr=cards.slice();
    arr.sort(function(a,b){
      if(mode==='discount') return (parseFloat(b.dataset.discount||'-999'))-(parseFloat(a.dataset.discount||'-999'));
      if(mode==='price') return (parseFloat(a.dataset.price||'0'))-(parseFloat(b.dataset.price||'0'));
      if(mode==='sample') return (parseFloat(b.dataset.sample||'0'))-(parseFloat(a.dataset.sample||'0'));
      return (a.dataset.name||'').localeCompare(b.dataset.name||'','ko');
    });
    arr.forEach(function(c){ g.appendChild(c); });
  }
  chips.forEach(function(ch){ ch.addEventListener('click', function(){
    chips.forEach(function(x){x.classList.remove('on')}); ch.classList.add('on');
    cat=ch.dataset.cat; apply();
  });});
  if(q) q.addEventListener('input', apply);
  if(sort) sort.addEventListener('change', apply);
})();