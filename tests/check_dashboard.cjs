const vm=require('node:vm'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'../docs');
const html=fs.readFileSync(path.join(root,'index.html'),'utf8');
const chartContext=new Proxy({}, {get:(_,name)=>['measureText'].includes(name)?(()=>({width:20})):(()=>{}),set:()=>true});
class Element {
 constructor(tag='div'){this.tag=tag;this.children=[];this.listeners={};this.value='';this.dataset={};this.style={setProperty(k,v){this[k]=v}};this.textContent='';this.hidden=false;this.attrs={}}
 append(...xs){this.children.push(...xs);if(this.tag==='select'&&!this.value&&this.children[0]?.value)this.value=this.children[0].value}
 replaceChildren(...xs){this.children=xs}
 addEventListener(name,fn){this.listeners[name]=fn}
 setAttribute(k,v){this.attrs[k]=v}
 getBoundingClientRect(){return {width:680,height:340,left:0,top:0}}
 getContext(){return chartContext}
 showModal(){this.open=true}
 close(){this.open=false}
}
const ids={};for(const m of html.matchAll(/<(\w+)\b[^>]*\bid="([^"]+)"/g)){ids[m[2]]=new Element(m[1]);}
ids['reg-var'].value='ET';ids['gallery-category'].value='all';ids['gallery-type'].value='all';
const buttons=['annual','spatial','regression','landcover','cropwater','gallery'].map(id=>{const el=ids['tab-'+id];el.dataset.tab=id;return el});
const document={getElementById:id=>ids[id],createElement:tag=>new Element(tag),querySelectorAll:()=>buttons,createTextNode:text=>text};
const sandbox={window:{devicePixelRatio:1,addEventListener:()=>{}},document,console,setTimeout,clearTimeout,Math,Number,String,URL,Blob};vm.createContext(sandbox);
for(const f of ['data.js','figures.js','boundary.js','app.js'])vm.runInContext(fs.readFileSync(path.join(root,f),'utf8'),sandbox);
const D=sandbox.window.AGRIGEO_DATA,figures=sandbox.window.AGRIGEO_FIGURES;
assert.equal(ids['annual-last'].textContent.includes('t/ha'),true);
assert.equal(ids['annual-table'].children.length,31);
assert.equal(ids['annual-cultivar'].children.map(e=>e.textContent).join('|'),'Cultivar 1|Cultivar 2|Cultivar 3|Cultivar 4');
ids['annual-metric'].value='Grain_WP_kg_m3';ids['annual-n'].value='225';ids['annual-metric'].listeners.change();
assert.equal(ids['annual-mean'].textContent.includes('kg/m³'),true);
ids['annual-start'].value='2010';ids['annual-end'].value='2020';ids['annual-start'].listeners.change();assert.equal(ids['annual-table'].children.length,11);assert.equal(ids['annual-last-label'].textContent,'2020 value');
buttons[1].listeners.click();assert.equal(ids['grid-count'].textContent,'247 / 247');ids['grid-location-filter'].value='SLV0001';ids['grid-location-filter'].listeners.change();assert.equal(ids['grid-id'].textContent,'SLV0001');
buttons[2].listeners.click();assert.equal(ids['reg-r2'].textContent,'0.192');assert.equal(ids['reg-n'].textContent,'1073');assert.equal(ids['reg-table'].children.length,4);
ids['reg-year'].value='2025';ids['reg-year'].listeners.change();const a=D.matched.season.filter(r=>r[0]===2025&&r[1]==='C2');let rmse=Math.sqrt(a.reduce((s,r)=>s+(r[4]-r[3])**2,0)/a.length);assert.equal(ids['reg-n'].textContent,String(a.length));assert.equal(ids['reg-rmse'].textContent,rmse.toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2})+' mm');
ids['reg-year'].value='all';ids['reg-period'].value='April';ids['reg-var'].value='T';ids['reg-var'].listeners.change();assert.equal(ids['reg-r2'].textContent,'—');
const expectedCrops=['Beans','Coffee','Maize','Sorghum','Sugarcane'];
const barNames=id=>ids[id].children.map(r=>r.children[0].textContent).sort();
buttons[3].listeners.click();assert.equal(ids['land-bars'].children.length,5);assert.deepEqual(barNames('land-bars'),expectedCrops);assert.equal(ids['land-area'].textContent,'663,867 ha');assert.equal(ids['land-largest'].textContent,'Maize');ids['land-system'].value='TI';ids['land-system'].listeners.change();assert.equal(ids['land-area'].textContent,'35,089 ha');assert.equal(ids['land-largest'].textContent,'Sugarcane');
buttons[4].listeners.click();assert.equal(ids['water-total'].textContent,'7,665.79 million m³');assert.equal(ids['water-bars'].children.length,5);assert.deepEqual(barNames('water-bars'),expectedCrops);assert.deepEqual(ids['water-metric'].children.map(e=>e.value),['Area_ha','ETa_Mm3','AETI_Mm3','T_Mm3','E_Mm3','I_Mm3']);
ids['water-method'].value='Capacity_capped';ids['water-method'].listeners.change();assert.equal(ids['water-total'].textContent,'7,630.54 million m³');ids['water-system'].value='TI';ids['water-system'].listeners.change();assert.equal(ids['water-total'].textContent,'388.32 million m³');assert.deepEqual(barNames('water-bars'),expectedCrops);
assert.equal(D.cropAccounting.length,30);assert.equal(D.landCover,undefined);assert.ok(D.cropAccounting.every(r=>!('ETa_mm' in r)&&!('WP_ETa_kg_m3' in r)&&!('ETa_RET' in r)&&r.Crop!=='ALL'));
buttons[5].listeners.click();assert.equal(figures.length,70);assert.equal(ids['gallery-items'].children.length,12);assert.ok(ids['gallery-count'].textContent.includes('of 70'));ids['gallery-next'].listeners.click();assert.equal(ids['gallery-page'].textContent,'Page 2 of 6');ids['gallery-prev'].listeners.click();assert.equal(ids['gallery-page'].textContent,'Page 1 of 6');
assert.ok(figures.every(f=>!f.file.includes('v3_qa_')&&!['land_cover_composition.jpeg','v3_cover_trees.png','v3_dominant_cover.png','v3_cover_snow_and_ice.png','crop_associated_et_volume.jpeg'].includes(f.file)));
for(const file of ['Growing_season_ET.png','Growing_season_T.png','All_months_pooled_ET.png']){assert.ok(!figures.some(f=>f.file===file),file);assert.ok(!fs.existsSync(path.join(root,'assets',file)),file)}
for(const f of figures){assert.ok(fs.existsSync(path.join(root,'assets',f.file)),f.file);for(const o of f.overlays){assert.ok(/^C[1-4]$/.test(o.label));assert.ok(o.left>=0&&o.top>=0&&o.left+o.width<100&&o.top+o.height<100,f.file)}}
ids['gallery-category'].value='land';ids['gallery-category'].listeners.change();ids['gallery-type'].value='map';ids['gallery-type'].listeners.change();assert.ok(ids['gallery-count'].textContent.includes('matching figures'));ids['gallery-subtopic'].value='Exploratory satellite class fractions';ids['gallery-subtopic'].listeners.change();assert.ok(ids['gallery-items'].children.length>0&&ids['gallery-items'].children.length<12);ids['gallery-type'].value='all';ids['gallery-type'].listeners.change();
ids['gallery-category'].value='regression';ids['gallery-category'].listeners.change();assert.equal(ids['gallery-items'].children.length,2);
ids['gallery-search'].value='transpiration';ids['gallery-search'].listeners.input();assert.ok(ids['gallery-items'].children.length>0&&ids['gallery-items'].children.length<2);
ids['gallery-items'].children[0].children[0].listeners.click();assert.equal(ids['figure-dialog'].open,true);
ids['figure-close'].listeners.click();assert.equal(ids['figure-dialog'].open,false);
ids['hero-figure'].listeners.click();assert.equal(ids['figure-title'].textContent,'Historical seasonal water deficit risk');
const boundary=sandbox.window.AGRIGEO_BOUNDARY;
assert.equal(boundary.crs,'EPSG:4326');assert.equal(boundary.rings.length,22);assert.equal(boundary.rings.reduce((n,r)=>n+r.length,0),24158);
for(const r of boundary.rings){assert.deepEqual(r[0],r[r.length-1]);assert.ok(r.every(([x,y])=>x>-90.2&&x<-87.5&&y>13.05&&y<14.55))}
const waterFigure=figures.find(f=>f.file==='cross_product_maps.png');
assert.equal(waterFigure.title,'Associated water-use maps: DSSAT');assert.equal(waterFigure.category,'water');assert.equal(waterFigure.headingOverlays.length,4);assert.equal(waterFigure.overlays.length,16);
ids['gallery-category'].value='water';ids['gallery-category'].listeners.change();ids['gallery-search'].value='Associated water-use maps';ids['gallery-search'].listeners.input();
assert.equal(ids['gallery-items'].children.length,1);
ids['gallery-items'].children[0].children[0].listeners.click();
assert.equal(ids['figure-title'].textContent,waterFigure.title);
const art=ids['figure-large'].children[0];
for(const o of waterFigure.headingOverlays)assert.ok(art.children.some(e=>e.textContent===o.label));
for(const f of ['app.js','data.js','figures.js','methodology.html'])assert.ok(!/(?:GF0{1,3}[12]01|GF0001|IB0065|SAFE\d|FIX\d)/.test(fs.readFileSync(path.join(root,f),'utf8')),f);
console.log('Passed dashboard mock tests: aliases, year range, selected grid, yearly regression, 70 figure references, five-crop filters and withheld diagnostics, pagination, gallery search/filter, figure overlays and dialog.');
