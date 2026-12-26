// StepperClock v2: the page the clock serves. One file, nothing loaded from outside.
#pragma once
#include <pgmspace.h>

static const char WEB_PAGE[] PROGMEM = R"HTML(<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Stepper clock</title>
<style>
:root{color-scheme:light dark}
body{font:16px system-ui,sans-serif;max-width:26rem;margin:0 auto;padding:1rem;line-height:1.4}
h1{font-size:1.3rem}h2{font-size:1.05rem;margin:1.6rem 0 .5rem}
#time{font-size:2.6rem;font-weight:700;font-variant-numeric:tabular-nums}
input,select,button{font:inherit;width:100%;padding:.6rem;margin:.25rem 0;box-sizing:border-box}
button{background:#0b3f94;color:#fff;border:0;border-radius:.4rem}
.row{display:flex;gap:.5rem;align-items:center}.row span{flex:2}.row button{flex:1}
#msg{min-height:1.4rem;font-weight:600}.warn{color:#c62828;color:light-dark(#c62828,#ff8a80)}[hidden]{display:none!important}
</style></head><body>
<h1>Stepper clock</h1>
<div id="time">--:--:--</div><div id="info"></div><p id="faults" class="warn"></p><p id="msg" role="status"></p>

<section id="wifi" hidden><h2>Wi-Fi</h2>
<p>With Wi-Fi the clock sets itself, also after a power cut.</p>
<label>Network<input id="ssid" list="nets" maxlength="32" autocapitalize="none" autocorrect="off"></label>
<datalist id="nets"></datalist>
<label>Password<input id="pass" type="password" maxlength="63" autocomplete="off"></label>
<button id="join">Connect</button></section>

<h2>Time</h2>
<label>Time zone<select id="zone"></select></label>
<label id="tzl" hidden>POSIX time zone<input id="tz" maxlength="47"></label>
<button id="now">Set the time from this device</button>

<h2>Digit height</h2><p>Moves a digit by about 0.1 mm.</p><div id="trims"></div>
<button id="home">Find home again</button>
<button id="finish" hidden>Finish setup</button>

<script>
const $=i=>document.getElementById(i);
// Summer time changes by itself, from these rules.
const Z=[["UTC","UTC0","UTC"],["Israel","IST-2IDT,M3.4.4/26,M10.5.0","Asia/Jerusalem"],
["UK, Ireland, Portugal","GMT0BST,M3.5.0/1,M10.5.0","Europe/London|Europe/Dublin|Europe/Lisbon"],
["Central Europe","CET-1CEST,M3.5.0,M10.5.0/3","Europe/Berlin|Europe/Paris|Europe/Amsterdam|Europe/Madrid|Europe/Rome|Europe/Vienna|Europe/Zurich|Europe/Brussels|Europe/Prague|Europe/Warsaw|Europe/Stockholm|Europe/Oslo|Europe/Copenhagen"],
["Eastern Europe","EET-2EEST,M3.5.0/3,M10.5.0/4","Europe/Athens|Europe/Helsinki|Europe/Kiev|Europe/Kyiv|Europe/Bucharest|Europe/Sofia|Europe/Riga|Europe/Tallinn|Europe/Vilnius"],
["US Eastern","EST5EDT,M3.2.0,M11.1.0","America/New_York|America/Toronto"],["US Central","CST6CDT,M3.2.0,M11.1.0","America/Chicago"],
["US Mountain","MST7MDT,M3.2.0,M11.1.0","America/Denver"],["US Pacific","PST8PDT,M3.2.0,M11.1.0","America/Los_Angeles"],
["India","IST-5:30","Asia/Kolkata|Asia/Calcutta"],["Japan, Korea","JST-9","Asia/Tokyo|Asia/Seoul"],
["Sydney, Melbourne","AEST-10AEDT,M10.1.0,M4.1.0/3","Australia/Sydney|Australia/Melbourne"],["Other","","-"]];
Z.forEach((z,i)=>$("zone").add(new Option(z[0],i)));
let first=true;
const say=t=>$("msg").textContent=t;
async function post(u,d={}){
  try{const r=await fetch(u,{method:"POST",headers:{"X-Clock":"1","Content-Type":"application/x-www-form-urlencoded"},body:new URLSearchParams(d)});
    const t=await r.text();say(t);return r.ok}catch(e){say("No answer from the clock. Try again.");return false}}
function showZone(tz){let i=Z.findIndex(z=>z[1]===tz);if(i<0)i=Z.length-1;$("zone").value=i;$("tz").value=tz;$("tzl").hidden=i!=Z.length-1}
for(let i=0;i<4;i++){const r=document.createElement("div");r.className="row";const s=document.createElement("span");s.textContent="Digit "+(i+1);r.append(s);
  for(const [n,d] of [["Up",-8],["Down",8]]){const b=document.createElement("button");b.textContent=n;b.onclick=()=>post("/trim",{digit:i,change:d});r.append(b)}$("trims").append(r)}
$("zone").onchange=()=>{const z=Z[$("zone").value];$("tzl").hidden=!!z[1];if(z[1])post("/zone",{tz:z[1]})};
$("tz").onchange=()=>post("/zone",{tz:$("tz").value.trim()});
$("now").onclick=()=>post("/time",{epoch:Math.round(Date.now()/1000)});
$("home").onclick=()=>post("/home");
$("finish").onclick=()=>post("/finish");
$("join").onclick=()=>{if(!$("ssid").value)return say("Enter the network's name.");post("/wifi",{ssid:$("ssid").value,pass:$("pass").value})};
async function poll(){try{const s=await(await fetch("/status")).json();
  $("time").textContent=s.valid?s.time:"--:--:--";
  $("info").textContent=[s.valid?s.date:"Time not set",s.wifi,s.rtc?s.temp+" °C":"clock module not found"].filter(Boolean).join(" · ");
  $("faults").textContent=s.faults.map((f,i)=>f?"Digit "+(i+1)+": "+f:"").filter(Boolean).join(" ");
  $("wifi").hidden=$("finish").hidden=!s.setup;
  if(first){first=false;showZone(s.tz);
    if(!s.zoneSet){const n=Intl.DateTimeFormat().resolvedOptions().timeZone;const z=Z.find(z=>z[2].split("|").includes(n));if(z){showZone(z[1]);post("/zone",{tz:z[1]})}}
    if(s.setup)scan()}}catch(e){}setTimeout(poll,1000)}
async function scan(){try{const l=await(await fetch("/scan")).json();if(l===null)return setTimeout(scan,2000);
  $("nets").replaceChildren(...[...new Set(l)].map(n=>new Option(n,n)))}catch(e){setTimeout(scan,3000)}}
poll();
</script></body></html>)HTML";
