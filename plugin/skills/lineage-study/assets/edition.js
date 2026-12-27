const edition=data.design;
const rootStyle=document.documentElement.style;
for(const k of ['paper','sheet','ink','accent'])rootStyle.setProperty('--'+k,edition[k]);
rootStyle.setProperty('--typeSize',edition.size+'px');
rootStyle.setProperty('--bookFont',({serif:'Georgia,"Songti SC",SimSun,serif',sans:'"Segoe UI","Microsoft YaHei",sans-serif',rounded:'"Avenir Next","PingFang SC",sans-serif'})[edition.font]);
Object.assign(document.documentElement.dataset,{layout:edition.layout,drawing:edition.drawing,interaction:edition.interaction});
function diagram(g){
 const {items:a,kind:k}=g,n=a.length,branch=k==='fork'||k==='merge',multi=k==='space'||k==='compare';
 const h=branch?(n-1)*84+24:multi?Math.ceil(n/2)*120+24:n*80+24;
 let art='',lines='';
 const line=(x,y,u,v)=>'<path d="M'+x+' '+y+'H'+(x+u)/2+'V'+v+'H'+u+'" stroke="currentColor" fill="none" stroke-width="2"/>';
 const pos=a.map((t,i)=>branch?[k==='fork'?(i?440:150):(i===n-1?440:150),k==='fork'?(i?54+(i-1)*84:h/2):(i===n-1?h/2:54+i*84)]:multi?[150+300*(i%2),70+120*Math.floor(i/2)]:[k==='time'?336:300,52+i*80]);
 if(k==='space')lines+='<path d="M250 '+(h-6)+'H6V6H594V'+(h-6)+'H350" fill="none" stroke="currentColor" stroke-width="3"/>';
 if(k==='time')lines+=line(112,42,112,h-42);
 a.forEach((t,i)=>{
  const [x,y]=pos[i];
  if(branch&&i<n-1)lines+=line(...pos[k==='fork'?0:i],...pos[k==='fork'?i+1:n-1]);
  if(!multi&&!branch&&i)lines+=line(...pos[i-1],x,y);
  if(k==='time')lines+='<circle cx="112" cy="'+y+'" r="6" fill="currentColor"/>'+line(112,y,x,y);
  const w=branch||multi?244:354;
  const label=t.length>10&&w<300?[t.slice(0,8),t.slice(8)]:[t];
  art+='<g class="piece"><rect x="'+(x-w/2)+'" y="'+(y-31)+'" width="'+w+'" height="62" rx="'+(edition.drawing==='wash'?16:3)+'"/>'+label.map((l,j)=>'<text text-anchor="middle" x="'+x+'" y="'+(y+6+j*23-(label.length-1)*11)+'">'+esc(l)+'</text>').join('')+'</g>';
  if(k==='process')art+='<text x="70" y="'+(y+7)+'">0'+(i+1)+'</text>';
 });
 return '<figure class="plate"><figcaption><strong>'+esc(g.title)+'</strong></figcaption><button type="button" aria-label="放大图示"><svg role="img" aria-label="'+esc(g.title)+'" viewBox="0 0 600 '+h+'">'+lines+art+'</svg></button><figcaption>'+esc(g.caption)+'</figcaption></figure>';
}
document.addEventListener('click',e=>{
 const b=e.target.closest('.plate button,.story-image img');
 if(!b)return;
 const d=q('plate-dialog');d.querySelector('section').replaceChildren((b.querySelector('svg')||b).cloneNode(true));d.showModal()
});
window.addEventListener('scroll',()=>{
 if(edition.interaction==='read')q('reading-meter').value=scrollY/Math.max(1,document.documentElement.scrollHeight-innerHeight)
},{passive:true});
