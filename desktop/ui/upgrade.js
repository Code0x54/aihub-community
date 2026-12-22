"use strict";
const fragment=location.hash.slice(1);
history.replaceState(null,"","/upgrade");
const start=/^([\w-]{43})\.([a-zA-Z-]{2,5})$/.exec(fragment);
const linked=/^linked=([a-f0-9]{64})\.([A-F0-9]{12})$/.exec(fragment);
if(start){
  sessionStorage.setItem("access",start[1]);
  sessionStorage.setItem("locale",start[2]);
}
const access=sessionStorage.getItem("access");
const lang=sessionStorage.getItem("locale")||"en";
const statusText=document.getElementById("progress"), retry=document.getElementById("retry");
document.documentElement.lang=lang;
async function run(result){
  retry.hidden=true;
  let terms={waitPro:"Connecting…",failPro:"Open Pro again from Community.",upgrade:"Retry"};
  try{
    const words=await (await fetch("/messages.json")).json();
    terms=words[lang]||words.en;
    statusText.textContent=terms.waitPro;
    if(!access)throw Error();
    const body=result?{action:"finish",challenge:result[1],code:result[2]}:{action:"begin"};
    const res=await fetch("/api",{method:"POST",headers:{"Content-Type":"application/json",Authorization:"Bearer "+access},body:JSON.stringify({op:"upgrade",...body})});
    const data=await res.json();
    if(data.native){statusText.textContent="AI Hub Pro ✓";return}
    if(data.url && /^http:\/\/127\.0\.0\.1:\d{1,5}\/#[\w-]{43}$/.test(data.url)){
      sessionStorage.removeItem("access");
      location.replace(data.url);
      return;
    }
    if(data.port===Number(location.port) && /^[0-9a-f]{64}$/.test(data.challenge)){
      location.replace("https://aihub.centurymin.com/billing/?lang="+lang.toLowerCase()+"#desktop="+data.port+"."+data.challenge);
      return;
    }
    throw Error();
  }catch{
    statusText.textContent=terms.failPro;
    retry.hidden=!access;
    retry.textContent=terms.upgrade;
  }
}
retry.onclick=()=>run(null);
run(linked);
