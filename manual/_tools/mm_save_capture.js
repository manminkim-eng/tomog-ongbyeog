// MM-MANUAL v1.1 공통 캡처 — 「💾 저장 · 불러오기 · 초기화」 절 그림 5장 (2026-12-19). 각 매뉴얼 _tools 사본은 직접 고치지 말 것(72 원본 → inject.py --save).
// usage: node mm_save_capture.js <repoDir(도구 index.html 폴더)> <outDir>   → sv1_dialog · sv2_reset · sv3_out · sv4_bar · sv5_undo .png + _marks_save.json
// 규격: 각 도구 capture 와 같게 1440×900 · DSF 1.25 · serviceWorkers block · 같은 폴더 serve.js(setup · server). MM_PORT 로 포트 변경(기본 8911).
// 출력 단추가 A4 탭에만 그려지는 도구: MM_OUTTAB=<그 탭을 여는 선택자> 를 주면 그것을 누름(없으면 글자 「A4 · 출력 · 산정서」 단추를 찾음). data-ex 에 공사명 · 작성자가 없는 도구는 sv3 을 찍지 않음(그 도구 매뉴얼은 save_section(has_ex=False)).
const {chromium}=require(process.env.MM_PW||'playwright');const fs=require('fs');const path=require('path');const {setup,server}=require('./serve');
const repo=path.resolve(process.argv[2]),out=path.resolve(process.argv[3]);fs.mkdirSync(out,{recursive:true});
const VW=1440,VH=900,DSF=1.25,PORT=+(process.env.MM_PORT||8911);
const FREEZE=`(()=>{const T=new Date(2026,11,19,10,0,0).getTime();const D=Date;class F extends D{constructor(...a){if(a.length)super(...a);else super(T);}static now(){return T;}}window.Date=F;window.alert=()=>{};window.confirm=()=>true;})();`;
const HIDE='.mm-hdr{position:static!important}#toast,.toast,#pwa-banner,.pwa-banner,.install-banner,.mm-install{display:none!important}';
(async()=>{
 const s=await server(repo,PORT);const b=await chromium.launch({args:['--lang=ko-KR']});
 const ctx=await b.newContext({viewport:{width:VW,height:VH},deviceScaleFactor:DSF,serviceWorkers:'block',locale:'ko-KR'});await setup(ctx);
 let pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));await pg.addInitScript(FREEZE);
 const go=async()=>{await pg.goto(`http://127.0.0.1:${PORT}/index.html`);await pg.evaluate(()=>document.fonts.ready);
   await pg.waitForFunction(()=>window.MMSave&&document.querySelector('.mm-save-btn'),null,{timeout:20000});await pg.waitForTimeout(3200);await pg.addStyleTag({content:HIDE});};
 await go();
 const meta={};
 /* 요소 하나를 찍고 안쪽 표시(번호)를 매김 — 고정 위치(창 · 띠)라 화면 좌표로 찍는다 */
 const shot=async(id,sel,marks,pad)=>{
  const info=await pg.evaluate(({sel,marks,pad})=>{const e=document.querySelector(sel);if(!e)return {err:'없음 '+sel};const r=e.getBoundingClientRect();
    const c={x:Math.max(0,r.left-pad),y:Math.max(0,r.top-pad),width:r.width+2*pad,height:r.height+2*pad};c.width=Math.min(c.width,innerWidth-c.x);c.height=Math.min(c.height,innerHeight-c.y);
    const m=[];(marks||[]).forEach(([q,label])=>{const t=e.querySelector(q)||document.querySelector(q);if(!t||!t.getClientRects().length)return;const a=t.getBoundingClientRect();
      m.push({n:m.length+1,label,x:+((a.left-c.x)/c.width*100).toFixed(2),y:+((a.top-c.y)/c.height*100).toFixed(2),w:+(a.width/c.width*100).toFixed(2),h:+(a.height/c.height*100).toFixed(2)});});
    return {c,m};},{sel,marks,pad:pad||12});
  if(info.err){errs.push(id+' '+info.err);return;}
  await pg.screenshot({path:path.join(out,id+'.png'),clip:info.c});meta[id]={w:Math.round(info.c.width),h:Math.round(info.c.height),marks:info.m};
 };
 /* ① 저장 창 */
 await pg.click('.mm-save-btn');await pg.waitForTimeout(500);
 await shot('sv1_dialog','.mm-save-dlg',[['.mm-save-f','💾 파일로 저장'],['.mm-save-ld','📂 파일 불러오기'],['.mm-save-add','저장 목록 — 이름 붙여 저장'],['.mm-save-meok','👤 내 정보'],['.mm-save-rs','🔄 입력 전체 초기화'],['.mm-save-clr','🧹 자동 임시 저장 지우기']]);
 await pg.keyboard.press('Escape');await pg.waitForTimeout(300);
 /* ③ 출력 전 확인 — 공사명 · 작성자 처음 값 그대로(새로 연 상태)에서 출력 단추. 칸이 없는 도구는 건너뜀 */
 const hasEx=await pg.evaluate(()=>{try{const ex=JSON.parse(document.getElementById('mm-save-js').getAttribute('data-ex')||'{}');return !!(ex.name||ex.author);}catch(e){return false;}});
 if(hasEx){
  const out=()=>pg.evaluate(()=>{const ex=JSON.parse(document.getElementById('mm-save-js').getAttribute('data-ex')||'{}');const q=ex.out||'.mm-btn-print,.mm-btn-pdf,.mm-btn-jpg';const t=[...document.querySelectorAll(q)][0];if(t){t.click();return true;}return false;});
  if(!await out()){   /* React 도구 등 — 출력 단추가 A4 탭에서만 그려지면 그 탭을 연 뒤 다시 */
   await pg.evaluate(sel=>{const t=sel?document.querySelector(sel):[...document.querySelectorAll('button,[role=tab],.tab,.tab-btn')].find(e=>/A4|계산서 출력|산정서|출력/.test(e.textContent||'')&&!e.closest('.mm-save-ui'));if(t)t.click();},process.env.MM_OUTTAB||'');
   await pg.waitForTimeout(1500);await out();}
  await pg.waitForTimeout(500);
  if(await pg.$('.mm-save-dlg'))await shot('sv3_out','.mm-save-dlg',[['.mm-save-fix','✏️ 고치기'],['.mm-save-pgo','그대로 출력']]);else errs.push('sv3_out 창 안 뜸(출력 단추 없음 또는 처음 값 아님)');
  await pg.keyboard.press('Escape');await pg.waitForTimeout(300);
 }
 /* ② 초기화 확인 창 → ⑤ 되돌리기 띠 */
 await pg.evaluate(()=>MMSave.reset());await pg.waitForTimeout(500);
 await shot('sv2_reset','.mm-save-dlg',[['.mm-save-rgo','초기화'],['.mm-save-close','취소']]);
 await pg.click('.mm-save-rgo');await pg.waitForTimeout(900);
 await shot('sv5_undo','.mm-save-undo',[['.mm-save-main','↩ 되돌리기']],8);
 /* ④ 되살리기 띠 — 처음 값과 다른 임시 저장을 두고 다시 열기 */
 const kv=await pg.evaluate(()=>{const o=MMSave.snap();o.data=Object.assign({},o.data,{__mmcap:1});return [MMSave.keys.auto,JSON.stringify(o)];});
 await pg.close();pg=await ctx.newPage();pg.on('pageerror',e=>errs.push(e.message));await pg.addInitScript(FREEZE);   /* 나가는 페이지의 자동 저장 정리가 지우지 않게 — 새 페이지가 열리기 직전에 넣음 */
 await pg.addInitScript(([k,v])=>{if(!sessionStorage.getItem('mmcap')){sessionStorage.setItem('mmcap','1');localStorage.setItem(k,v);}},kv);
 await go();
 await shot('sv4_bar','.mm-save-bar',[['.mm-save-main','되살리기'],['.mm-save-x','버리기']],8);
 fs.writeFileSync(path.join(out,'_marks_save.json'),JSON.stringify(meta,null,1));
 console.log(JSON.stringify({hasEx,sizes:Object.fromEntries(Object.entries(meta).map(([k,v])=>[k,v.w+'x'+v.h+' 표시'+v.marks.length])),errs},null,1));
 await b.close();s.close();
})();
