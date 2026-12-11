const state={stalls:[],cart:[],selectedStall:null};
const $=id=>document.getElementById(id), money=n=>'RM'+Number(n).toFixed(2);
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
async function init(){
  if(location.protocol==='file:'){$('stallGrid').innerHTML='<div class="load-error"><b>Please start the website with Python.</b><br>This page was opened directly from the folder. Double-click <code>start_website.bat</code> (Windows) or run <code>python main.py</code>, then use the address shown in the terminal (http://127.0.0.1:5050).</div>';return;}
  try{const r=await fetch('/api/menu');if(!r.ok)throw Error('HTTP '+r.status);const d=await r.json();state.stalls=d.stalls;$('stallTotal').textContent=String(d.stalls.length).padStart(2,'0')+' STALLS';renderStalls();}
  catch(e){$('stallGrid').innerHTML='<div class="load-error"><b>Menu could not load.</b><br>Please make sure the Python server is still running (keep the terminal window open), then refresh this page.</div>';}
}
function stallPicture(s,cls){const bg='';return `<div class="${cls}">${bg}<img class="pic-main" src="${esc(s.image)}" alt="${esc(s.name)} food" loading="lazy" onerror="this.parentNode.innerHTML='<span class=&quot;pic-fallback&quot;>${esc(s.icon)}</span>'"></div>`;}
function renderStalls(){$('stallGrid').innerHTML=state.stalls.map(s=>`<button class="stall-card" data-stall="${s.id}">${stallPicture(s,'stall-pic')}<div class="stall-body"><h3>${esc(s.name)}</h3><p>${esc(s.description)}</p><span class="view-menu">View menu →</span></div></button>`).join('');document.querySelectorAll('[data-stall]').forEach(b=>b.onclick=()=>openStall(b.dataset.stall));}
function openStall(id){state.selectedStall=state.stalls.find(s=>s.id===id);const s=state.selectedStall;$('menuTitle').textContent=s.name;$('menuDescription').textContent=s.description;$('menuContent').innerHTML=stallPicture(s,'menu-banner')+s.categories.map(c=>`<div class="category-block"><h3 class="category-title">${esc(c.name)}</h3><div class="menu-items">${c.items.map(i=>`<article class="menu-card">${i.photo?`<img class="item-photo" src="${esc(i.photo)}" alt="${esc(i.name)}" loading="lazy" data-zoom="${esc(i.photo)}" data-title="${esc(i.name)}" onerror="this.outerHTML='<span class=&quot;item-icon&quot;>${esc(i.icon||'🍽️')}</span>'">`:`<span class="item-icon">${esc(i.icon||'🍽️')}</span>`}<div class="item-info"><h4>${esc(i.name)}${i.signature?' <span class="fav-badge">★ Favourite</span>':''}</h4><p>${esc(i.subtype||i.type)} · ${i.available?'Available':'Unavailable'}</p><div class="price">${money(i.price)}</div></div><button class="add-button" data-add="${i.id}" ${i.available?'':'disabled'}>＋ Add</button></article>`).join('')}</div></div>`).join('');document.querySelectorAll('[data-add]').forEach(b=>b.onclick=()=>addToCart(s.id,b.dataset.add));$('menuSection').hidden=false;$('menuSection').scrollIntoView({behavior:'smooth'});}
function addToCart(sid,iid){const s=state.stalls.find(x=>x.id===sid),i=s.categories.flatMap(c=>c.items).find(x=>x.id===iid),line=state.cart.find(x=>x.stallId===sid&&x.itemId===iid);if(line)line.quantity++;else state.cart.push({stallId:sid,itemId:iid,name:i.name,stallName:s.name,price:i.price,quantity:1});renderCart();}
function changeQty(i,d){state.cart[i].quantity+=d;if(state.cart[i].quantity<1)state.cart.splice(i,1);renderCart();}function removeLine(i){state.cart.splice(i,1);renderCart();}
function renderCart(){const count=state.cart.reduce((n,x)=>n+x.quantity,0),total=state.cart.reduce((n,x)=>n+x.price*x.quantity,0);$('cartCount').textContent=count;$('subtotal').textContent=money(total);$('total').textContent=money(total);$('modalTotal').textContent=money(total);$('checkoutOpen').disabled=!count;if(!count){$('cartList').innerHTML='<div class="empty-cart"><span>🥡</span><h3>Your cart is waiting</h3><p>Add something delicious from one of the stalls.</p></div>';return;}$('cartList').innerHTML=state.cart.map((x,i)=>`<div class="cart-row"><div><h4>${esc(x.name)}</h4><p>${esc(x.stallName)} · ${money(x.price)} each</p></div><div class="qty-control"><button data-minus="${i}">−</button><b>${x.quantity}</b><button data-plus="${i}">＋</button></div><div class="line-price">${money(x.price*x.quantity)}<br><button class="remove-button" data-remove="${i}">×</button></div></div>`).join('');document.querySelectorAll('[data-minus]').forEach(b=>b.onclick=()=>changeQty(+b.dataset.minus,-1));document.querySelectorAll('[data-plus]').forEach(b=>b.onclick=()=>changeQty(+b.dataset.plus,1));document.querySelectorAll('[data-remove]').forEach(b=>b.onclick=()=>removeLine(+b.dataset.remove));}
function show(id){$(id).hidden=false}function hide(id){$(id).hidden=true}document.querySelectorAll('[data-close]').forEach(b=>b.onclick=()=>hide(b.dataset.close));
$('cartJump').onclick=()=>$('cartSection').scrollIntoView({behavior:'smooth'});$('backToStalls').onclick=()=>$('stalls').scrollIntoView({behavior:'smooth'});$('checkoutOpen').onclick=()=>show('checkoutModal');
$('paymentMethod').onchange=()=>{const qr=$('paymentMethod').value==='qr';$('paymentDetailsLabel').childNodes[0].textContent=qr?'QR transaction/reference ID':'Cash received (RM)';$('paymentDetails').type=qr?'text':'number';$('paymentDetails').min=qr?'':'0.01';$('paymentDetails').step=qr?'':'0.01';$('paymentDetails').placeholder=qr?'Enter transaction/reference ID':'Enter amount';};
$('checkoutForm').onsubmit=async e=>{e.preventDefault();$('formError').textContent='';$('payButton').disabled=true;$('payButton').textContent='Processing…';const f=new FormData(e.target),payload={student_id:f.get('student_id'),name:f.get('name'),phone:f.get('phone'),email:f.get('email'),payment_method:f.get('payment_method'),payment_details:f.get('payment_details'),items:state.cart.map(x=>({stall_id:x.stallId,item_id:x.itemId,quantity:x.quantity}))};try{const r=await fetch('/api/checkout',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)}),d=await r.json();if(!r.ok)throw Error(d.error||'Checkout failed');hide('checkoutModal');renderReceipt(d.receipt);state.cart=[];renderCart();e.target.reset();$('paymentMethod').dispatchEvent(new Event('change'));show('receiptModal');}catch(err){$('formError').textContent=err.message;}finally{$('payButton').disabled=false;$('payButton').textContent='Confirm order';}};
function renderReceipt(r){setTimeout(()=>{const b=document.getElementById('receiptTrack');if(b)b.onclick=()=>{hide('receiptModal');startTracking(r.order_id);};},0);$('receiptContent').innerHTML=`<span class="eyebrow">PAYMENT SUCCESSFUL</span><h2 class="receipt-title">Thank you for your order!</h2><p class="receipt-meta">${esc(r.receipt_id)}<br>${esc(r.date)}<br>Student: ${esc(r.student)} (${esc(r.student_id)})</p><div class="receipt-lines">${r.items.map(x=>`<div class="receipt-line"><span>${esc(x.name)} × ${x.quantity}<small style="display:block;color:#71817a">${esc(x.stall)}</small></span><b>${money(x.subtotal)}</b></div>`).join('')}</div><div class="receipt-grand"><span>Total paid</span><strong>${money(r.total)}</strong></div><p class="receipt-meta">Payment: ${esc(r.payment.method)} · ${esc(r.payment.status)}${r.payment.change!==undefined?'<br>Change: '+money(r.payment.change):''}${r.payment.reference?'<br>Reference: '+esc(r.payment.reference):''}</p><button class="track-link" id="receiptTrack">📦 Track this order</button>`;}
$('doneButton').onclick=()=>hide('receiptModal');

/* ---------- Order tracking ---------- */
const STEPS=[['Queued','Order received'],['Cooking','Cooking'],['Ready','Ready for pickup']];
let trackTimer=null,trackQuery='';
function remember(id){try{const l=JSON.parse(localStorage.getItem('unimasOrders')||'[]').filter(x=>x!==id);l.unshift(id);localStorage.setItem('unimasOrders',JSON.stringify(l.slice(0,5)));}catch(e){}}
function recent(){try{return JSON.parse(localStorage.getItem('unimasOrders')||'[]');}catch(e){return[];}}
function stallStatusText(s){return s.status==='Ready'?'✅ Done cooking - ready for pickup':s.status==='Cooking'?'👨‍🍳 Being cooked now':'⏳ Waiting for the stall to start';}
function orderCard(o){
  const badge={'Order received':'badge-wait','In progress':'badge-cook','Ready for pickup':'badge-ready'}[o.status]||'badge-wait';
  return `<article class="track-card"><div class="track-head"><div><b>${esc(o.order_id)}</b><small>${esc(o.student)} · ${esc(o.time)} · ${money(o.total)}</small></div><span class="status-badge ${badge}">${esc(o.status)}</span></div>`+
  o.stalls.map(s=>{const at=STEPS.findIndex(x=>x[0]===s.status);return `<div class="track-stall"><div class="track-stall-top"><h4>${esc(s.stall)}</h4><span class="stall-state st-${s.status.toLowerCase()}">${stallStatusText(s)}</span></div><ol class="steps">${STEPS.map((st,i)=>`<li class="${i<at?'done':i===at?(s.status==='Ready'?'done':'now'):''}"><i></i>${st[1]}</li>`).join('')}</ol><p class="track-items">${s.items.map(i=>esc(i.name)+' × '+i.quantity).join(' · ')}</p></div>`}).join('')+`</article>`;
}
async function loadTracking(){
  const q=trackQuery; if(!q)return; $('trackError').textContent='';
  const isOrder=/^UNI/i.test(q);
  try{
    const r=await fetch(isOrder?'/api/order?id='+encodeURIComponent(q):'/api/orders?student_id='+encodeURIComponent(q)),d=await r.json();
    if(!r.ok)throw Error(d.error||'Could not load order');
    const orders=isOrder?[d.order]:d.orders;
    if(!orders.length){$('trackResults').innerHTML='';$('trackError').textContent='No orders found for that Student ID yet.';return;}
    if(isOrder)remember(orders[0].order_id);
    $('trackResults').innerHTML=orders.map(orderCard).join('');
    clearTimeout(trackTimer);
    if(orders.some(o=>o.status!=='Ready for pickup'))trackTimer=setTimeout(loadTracking,4000);
  }catch(e){$('trackResults').innerHTML='';$('trackError').textContent=e.message;clearTimeout(trackTimer);}
}
function startTracking(q,scroll=true){trackQuery=q.trim();$('trackInput').value=trackQuery;loadTracking();if(scroll)$('trackSection').scrollIntoView({behavior:'smooth'});}
$('trackForm').onsubmit=e=>{e.preventDefault();startTracking($('trackInput').value);};
$('trackJump').onclick=()=>$('trackSection').scrollIntoView({behavior:'smooth'});
init();
{const last=recent()[0];if(last)startTracking(last,false);}

/* ---------- Click a food photo to enlarge ---------- */
document.addEventListener('click',e=>{
  const img=e.target.closest('.item-photo');
  if(img){const box=document.createElement('div');box.className='lightbox';box.innerHTML=`<figure><img src="${img.dataset.zoom}" alt=""><figcaption>${img.dataset.title}</figcaption></figure>`;box.onclick=()=>box.remove();document.body.appendChild(box);return;}
});
document.addEventListener('keydown',e=>{if(e.key==='Escape')document.querySelectorAll('.lightbox').forEach(b=>b.remove());});

/* ---------- Interactive OOP Tour (R1 - R10) ---------- */
const tour={data:null,current:0,seen:new Set(),demoCache:{}};
async function openTour(){
  const box=$('tourResults');
  if(!box.hidden){box.hidden=true;$('tourOpen').textContent='Start OOP Tour ↗';return;}
  $('tourOpen').textContent='Close OOP Tour ✕';
  if(!tour.data){
    try{const r=await fetch('/api/tour');if(!r.ok)throw Error();tour.data=await r.json();}
    catch(e){box.innerHTML='<div class="load-error">OOP Tour could not be loaded. Make sure the Python server is running.</div>';box.hidden=false;return;}
    renderTourShell();
  }
  box.hidden=false;box.scrollIntoView({behavior:'smooth',block:'nearest'});
}
function renderTourShell(){
  const d=tour.data;
  $('tourResults').innerHTML=`<div class="tour-head"><div><h3>${esc(d.title)}</h3><p>Click <b>R1 to R10</b> to see which lines of code satisfy each requirement, then press <b>Run live demo</b> to watch the real Python classes work.</p></div><div class="tour-progress"><span id="tourCount"></span><div class="tour-bar"><i id="tourBar"></i></div></div></div>
  <div class="tour-layout"><nav class="tour-nav" aria-label="Requirements">${d.items.map((it,i)=>`<button class="tour-tab" data-i="${i}"><b>${esc(it.id)}</b><span>${esc(it.title)}</span><i class="tick">✓</i></button>`).join('')}</nav><article class="tour-detail" id="tourDetail" aria-live="polite"></article></div>`;
  document.querySelectorAll('.tour-tab').forEach(b=>b.onclick=()=>selectReq(+b.dataset.i));
  selectReq(0);
}
function evidenceRows(list){
  if(!list.length)return '<p class="no-evidence">No lines found for this part in the current edition.</p>';
  const groups={};list.forEach(e=>(groups[e.file]=groups[e.file]||[]).push(e));
  return Object.entries(groups).map(([file,rows])=>`<div class="code-file"><div class="code-file-name">📄 ${esc(file)} <small>${rows.length} line${rows.length>1?'s':''}</small></div><div class="code-box">${rows.map(r=>`<button class="code-row" data-loc="${esc(file)}:${r.line}" title="Click to copy ${esc(file)}:${r.line}"><span class="ln">${r.line}</span><code>${esc(r.code)}</code><em>${esc(r.note)}</em></button>`).join('')}</div></div>`).join('');
}
function selectReq(i){
  const it=tour.data.items[i];tour.current=i;tour.seen.add(i);
  document.querySelectorAll('.tour-tab').forEach(b=>{const n=+b.dataset.i;b.classList.toggle('active',n===i);b.classList.toggle('seen',tour.seen.has(n));});
  $('tourCount').textContent=`${tour.seen.size} / ${tour.data.items.length} explored`;$('tourBar').style.width=(tour.seen.size/tour.data.items.length*100)+'%';
  const n=tour.data.items.length;
  $('tourDetail').innerHTML=`<div class="req-title"><span class="req-badge">${esc(it.id)}</span><h4>${esc(it.title)}</h4></div><p class="req-summary">${esc(it.summary)}</p>
  <h5>Where is it in the code? <small>(click a line to copy its location)</small></h5><div class="evidence">${evidenceRows(it.evidence)}</div>
  ${it.has_demo?`<button class="demo-button" id="demoRun">▶ Run live demo</button><div class="demo-output" id="demoOut" hidden></div>`:''}
  <div class="req-nav"><button class="text-button" id="reqPrev" ${i===0?'disabled':''}>← Previous</button><span>${i+1} of ${n}</span><button class="text-button" id="reqNext" ${i===n-1?'disabled':''}>Next →</button></div>`;
  $('reqPrev').onclick=()=>selectReq(i-1);$('reqNext').onclick=()=>selectReq(i+1);
  if(it.has_demo)$('demoRun').onclick=()=>runDemo(it.id);
  document.querySelectorAll('.code-row').forEach(r=>r.onclick=()=>{
    document.querySelectorAll('.code-row.picked').forEach(x=>x.classList.remove('picked'));r.classList.add('picked');
    try{navigator.clipboard.writeText(r.dataset.loc).catch(()=>{});}catch(e){}
    const tip=r.querySelector('em');if(tip&&!tip.dataset.o){tip.dataset.o=tip.textContent;tip.textContent='copied '+r.dataset.loc;setTimeout(()=>{tip.textContent=tip.dataset.o;delete tip.dataset.o;},1200);}
  });
}
async function runDemo(id){
  const out=$('demoOut'),btn=$('demoRun');out.hidden=false;out.innerHTML='<div class="demo-line info">Running Python...</div>';btn.disabled=true;
  try{
    const r=await fetch('/api/tour/demo?id='+encodeURIComponent(id)),d=await r.json();
    out.innerHTML='<div class="demo-bar"><i></i><i></i><i></i><span>Python output</span></div>'+d.lines.map((l,k)=>`<div class="demo-line ${esc(l.kind)}" style="animation-delay:${k*70}ms">${l.kind==='ok'?'✓':l.kind==='err'?'✗':'›'} ${esc(l.text)}</div>`).join('');
  }catch(e){out.innerHTML='<div class="demo-line err">✗ Demo could not run.</div>';}
  btn.disabled=false;btn.textContent='↻ Run again';
}
$('tourOpen').onclick=openTour;
document.addEventListener('keydown',e=>{
  if($('tourResults').hidden||!tour.data||/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName))return;
  if(e.key==='ArrowRight'&&tour.current<tour.data.items.length-1)selectReq(tour.current+1);
  if(e.key==='ArrowLeft'&&tour.current>0)selectReq(tour.current-1);
});
