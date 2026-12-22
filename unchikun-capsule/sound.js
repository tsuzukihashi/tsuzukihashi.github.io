// All sound is made here with Web Audio. Nothing plays, and no AudioContext exists, until a click with sound switched on.
const Sound=(()=>{
  let ac,bgmOn=true,sfxOn=true,next=0,beat=0,timer,noise;
  function wake(){if(!bgmOn&&!sfxOn)return;try{ac=ac||new (window.AudioContext||window.webkitAudioContext)();ac.resume();if(!noise){noise=ac.createBuffer(1,ac.sampleRate,ac.sampleRate);const d=noise.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1}}catch(e){ac=null}}
  function tone(f,t,len,vol,type='sine',to){const o=ac.createOscillator(),g=ac.createGain();o.type=type;o.frequency.setValueAtTime(f,t);if(to)o.frequency.exponentialRampToValueAtTime(to,t+len);
    g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(vol,t+.008);g.gain.exponentialRampToValueAtTime(.0001,t+len);o.connect(g).connect(ac.destination);o.start(t);o.stop(t+len+.02)}
  function hiss(t,len,vol,freq,to){const s=ac.createBufferSource(),f=ac.createBiquadFilter(),g=ac.createGain();s.buffer=noise;s.loop=true;f.type='bandpass';f.frequency.setValueAtTime(freq,t);if(to)f.frequency.exponentialRampToValueAtTime(to,t+len);
    g.gain.setValueAtTime(vol,t);g.gain.exponentialRampToValueAtTime(.0001,t+len);s.connect(f).connect(g).connect(ac.destination);s.start(t);s.stop(t+len)}
  // A slow music box: four bars, a wandering tune over broken chords.
  const chord=[[57,60,64,67],[53,57,60,64],[48,52,55,59],[55,59,62,65]],tune=[76,0,74,72,0,71,72,0, 69,0,72,0,67,0,0,0, 71,0,72,74,0,76,79,0, 74,0,0,71,0,0,0,0];
  const hz=n=>440*Math.pow(2,(n-69)/12);
  function tick(){if(!ac||!bgmOn||document.hidden)return;if(next<ac.currentTime)next=ac.currentTime+.05;
    while(next<ac.currentTime+.4){const b=beat%32,c=chord[b>>3];tone(hz(c[[0,2,1,3,2,1,3,2][b&7]]),next,1.1,.025);if(tune[b])tone(hz(tune[b]),next,1.7,.045,'triangle');next+=.29;beat++}}
  const fx={
    hit:n=>{const v=Math.min(.3,.02+n*.018);tone(300-n*8,ac.currentTime,.09,v,'triangle',120);hiss(ac.currentTime,.04,v*.6,2600)},
    crack:()=>{for(let i=0;i<4;i++)hiss(ac.currentTime+i*.03,.03,.25,3800-i*500)},jump:()=>tone(260,ac.currentTime,.14,.08,'triangle',480),
    paper:()=>[76,81,88].forEach((n,i)=>tone(hz(n),ac.currentTime+i*.08,.35,.09,'triangle')),flag:()=>[72,79].forEach((n,i)=>tone(hz(n),ac.currentTime+i*.09,.25,.07,'triangle')),
    leap:a=>{const t=ac.currentTime,f={jump:300,jump2:380,jump3:480,long:340,back:420,side:400,kick:440}[a]||300;tone(f,t,.18,.08,'triangle',f*1.9);if(a==='jump3'||a==='back')tone(f*1.5,t+.12,.25,.05,'triangle',f*2.6);if(a==='kick')hiss(t,.06,.2,1500)},
    land:h=>{const t=ac.currentTime;tone(170,t,.09,.05+Math.min(.12,h*.03),'triangle',70);hiss(t,.05,.04+Math.min(.1,h*.03),700)},skid:()=>hiss(ac.currentTime,.28,.12,1800,900),spin:()=>tone(520,ac.currentTime,.2,.07,'triangle',980),slam:()=>{tone(130,ac.currentTime,.25,.25,'triangle',45);hiss(ac.currentTime,.12,.25,500)},
    splash:()=>{const t=ac.currentTime;hiss(t,.45,.3,900,300);tone(420,t+.05,.2,.08,'sine',160)},
    hot:()=>{tone(700,ac.currentTime,.25,.1,'triangle',1500);hiss(ac.currentTime,.3,.15,3000)},flat:()=>{const t=ac.currentTime;hiss(t,.18,.35,420,160);tone(190,t,.3,.2,'triangle',50);[67,63,60,55].forEach((n,i)=>tone(hz(n),t+.35+i*.16,.3,.08,'triangle'))},
    broken:()=>{for(let i=0;i<9;i++)hiss(ac.currentTime+i*.035,.05,.3,4500-i*380);tone(220,ac.currentTime+.2,.7,.12,'triangle',70)},
    goal:()=>{[72,76,79,84].forEach((n,i)=>tone(hz(n),ac.currentTime+i*.1,.6,.1,'triangle'));hiss(ac.currentTime+.35,1.9,.22,900,240)},encase:()=>{const t=ac.currentTime;for(let i=0;i<5;i++)hiss(t+i*.05,.03,.12,1400);[67,72,76].forEach((n,i)=>tone(hz(n),t+.25+i*.07,.3,.08,'triangle'))},press:()=>tone(620,ac.currentTime,.06,.05,'triangle')};
  return {wake,play(k,n){if(ac&&sfxOn)fx[k](n)},set(b,s){bgmOn=b;sfxOn=s;clearInterval(timer);timer=setInterval(tick,120)}};
})();
