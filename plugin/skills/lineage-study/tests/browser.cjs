const {chromium}=require('playwright'),assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({channel:process.env.BROWSER_CHANNEL||'chrome',headless:true});
 try{
 for(const width of [1440,390]){
 const page=await browser.newPage({viewport:{width,height:880}});
 page.setDefaultTimeout(4000);
 await page.addInitScript(()=>{window.toolsForTest={};Object.defineProperty(document,'modelContext',{value:{registerTool:t=>window.toolsForTest[t.name]=t}})});
 const errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto(require('url').pathToFileURL(process.argv[2]).href);
 const prologue=await page.evaluate(()=>data.chapters[0].type==="prologue");
 if(prologue){
  assert.deepEqual(await page.evaluate(()=>[chapterNumber(0),chapterNumber(1),chapterNumber(data.chapters.length-1)]),['序章','01','尾声']);
 }
 const id=await page.evaluate(()=>Object.keys(values).find(k=>values[k].profile?.summary));
 if(id){
  await page.evaluate(k=>select(k),id);
  await page.locator('#person-profile summary').click();
  assert.ok(await page.locator('#person-profile article').innerText());
  await page.locator('#person-profile article button').first().click();
  assert.ok(await page.locator('#story-title').isVisible());
  await page.locator('#network-tab').click();
  await page.evaluate(()=>{active='';update()});
 }
 const count=await page.locator('.forest .mark').count();
 assert.ok(count,JSON.stringify(errors));
 await page.locator('#detail-switch').click();
 assert.ok(await page.locator('.forest .mark').count()>=count);
 await page.locator('#net-tab').click();
 assert.ok(await page.locator('#network-svg .mark').count());
 await page.locator('#tree-tab').click();
 await page.locator('#screen').click();await page.waitForFunction(()=>isFull());
 await page.locator('#screen').click();await page.waitForFunction(()=>!isFull());
 const pic=await page.evaluate(()=>[...photo].find(x=>x[1])?.[0]);
 if(pic){
  await page.evaluate(id=>select(id),pic);
  await page.locator('#network-photo').click();
  await page.locator('#enlarge img').evaluate(i=>i.decode());
  await page.locator('#enlarge button').click();
  await page.locator('#network-back').click()
 }
 await page.locator('#zoom-in').click();
 await page.locator('.forest .mark').first().click();
 await page.locator('#network-back').click();
 await page.locator('#pick').click();
 await page.locator('.forest .mark').first().click();
 assert.ok(await page.locator('.mark.picked').count());
 await page.locator('#pick').click();
 await page.locator('#pick').click();
 await page.locator('#clear-picks').click();
 await page.locator('.forest .edge').first().evaluate(e=>toggleEdge(storyEdges.get(e.dataset.edge)));
 await page.locator('#compose').click();
 assert.ok(await page.locator('#copy-selection').isVisible());
 const answer=await page.evaluate(async()=>{
 const run=async(k,a)=>JSON.parse((await window.toolsForTest[k].execute(a)).content[0].text);
 const {edges,selectionId}=await run('lineage_read_selection',{});
 return run('lineage_preview_draft',{selectionId,draft:{title:'浏览器自测',opener:'测试',scenes:[{title:'测试',paragraphs:[edges[0].claim],ids:edges.map(e=>e.id)}],question:'测试',answer:'测试'}});
 });
 assert.ok(answer.previewed,JSON.stringify(answer));
 await page.locator('#collect').click();
 assert.ok(await page.locator('#save-book').isVisible());
 await page.evaluate(()=>{window.saved='';HTMLAnchorElement.prototype.click=async function(){window.saved=await (await fetch(this.href)).text()}});

 await page.locator('#save-book').click();
 await page.waitForFunction(()=>window.saved);
 const saved=await page.evaluate(()=>window.saved);
 await page.evaluate(()=>localStorage.clear());
 await page.goto('about:blank');
 await page.evaluate(s=>{document.open();document.write(s);document.close()},saved);
 await page.locator('#story-tab').click();
 assert.ok((await page.locator('#story-index').innerText()).includes('浏览器自测'));
 assert.ok(await page.locator('#story-title').isVisible());
 await page.locator('#network-tab').click();
 assert.deepEqual(errors,[]);
 assert.ok(await page.evaluate(()=>[...document.images].every(i=>!i.hasAttribute("src")||i.naturalWidth>0)));
 console.log(width,count,'OK');
 await page.close()
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});

