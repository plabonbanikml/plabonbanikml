const $ = id => document.getElementById(id);
const board=$('board'), status=$('status'), reset=$('reset'), promo=$('promotion');
const files='abcdefgh', glyph={p:'♟',n:'♞',b:'♝',r:'♜',q:'♛',k:'♚'}, names={p:'pawn',n:'knight',b:'bishop',r:'rook',q:'queen',k:'king'};
let game, selected=null, legal=[], pending=null, busy=false, worker=null, failed=false;
function render(){
 const hist=game.history({verbose:true}), last=hist.at(-1); board.replaceChildren();
 for(let r=8;r>=1;r--) for(let f=0;f<8;f++){
  const square=files[f]+r,p=game.get(square),b=document.createElement('button');
  b.type='button';b.className='sq '+((r+f)%2===0?'light':'dark');
  if(p){b.textContent=glyph[p.type];b.classList.add(p.color==='w'?'white-piece':'black-piece');}
  b.setAttribute('aria-label',square+(p?' '+(p.color==='w'?'white ':'black ')+names[p.type]:''));
  if(last&&(last.from===square||last.to===square))b.classList.add('last');
  if(selected===square)b.classList.add('selected');
  if(legal.some(m=>m.to===square)){b.classList.add('legal');if(p)b.classList.add('capture');}
  if(f===0||r===1){const c=document.createElement('span');c.className='coord';c.textContent=(f===0?r:'')+(r===1?files[f]:'');b.append(c);}
  b.disabled=busy||failed||!!pending||game.isGameOver()||game.turn()!=='w';b.addEventListener('click',()=>clickSquare(square));board.append(b);
 }
 status.textContent=failed?'Engine unavailable. Check connection and restart.':game.isCheckmate()?`Checkmate · ${game.turn()==='w'?'Computer':'You'} win`:game.isDraw()?'Draw · game over':pending?'Choose a promotion piece':busy?'Computer is thinking…':`Your move${game.inCheck()?' · CHECK':''}`;
 promo.hidden=!pending;
}
function clear(){selected=null;legal=[];pending=null;}
function clickSquare(s){if(busy||failed||pending||game.isGameOver()||game.turn()!=='w')return;
 const targets=legal.filter(m=>m.to===s);
 if(targets.length){if(targets.some(m=>m.promotion)){pending={from:selected,to:s};render();return;}makeMove({from:selected,to:s});return;}
 if(game.get(s)?.color==='w'&&selected!==s){selected=s;legal=game.moves({square:s,verbose:true});}else clear();render();
}
function makeMove(m){game.move(m);clear();render();computer();}
function stop(){if(worker)worker.terminate();worker=null;busy=false;}
function error(){stop();failed=true;render();}
function computer(){if(game.turn()!=='b'||game.isGameOver())return;busy=true;render();try{
 const w=new Worker('./engine.js',{type:'module'});worker=w;
 w.onmessage=({data})=>{if(worker!==w)return;if(!data.move){error();return;}try{game.move(data.move);stop();render();}catch(e){error();}};
 w.onerror=()=>{if(worker===w)error();};w.postMessage({history:game.history()});
 }catch(e){error();}}
function init(Chess){game=new Chess();reset.disabled=false;reset.addEventListener('click',()=>{stop();failed=false;clear();game.reset();render();});promo.querySelectorAll('button').forEach(b=>b.addEventListener('click',()=>{if(pending)makeMove({...pending,promotion:b.dataset.promo});}));render();}
try{const {Chess}=await import('https://cdn.jsdelivr.net/npm/chess.js@1.4.0/+esm');init(Chess);}catch(e){status.textContent='Chess rules could not load. Check your internet connection and reload.';}
