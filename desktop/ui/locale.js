"use strict";
const L = (() => {
  const names = {en:"English",ko:"한국어",ja:"日本語","zh-CN":"简体中文",es:"Español","pt-BR":"Português do Brasil",fr:"Français",de:"Deutsch"};
  let lang="en", choice="auto", revision="", system="", catalog, pending=false;
  function detect(tags){
    for (const tag of tags) {
      try {
        const loc=new Intl.Locale(tag);
        if(loc.language==="zh"){
          if(loc.script==="Hans" || (!loc.script && !["TW","HK","MO"].includes(loc.region)))return "zh-CN";
        }else if(loc.language==="pt")return "pt-BR";
        else if(Object.hasOwn(names,loc.language))return loc.language;
      }catch{}
    }
    return "en";
  }
  function text(k,n){
    const table=catalog[lang];
    if(typeof n==="number" && table[k+"_one"] && new Intl.PluralRules(lang).select(n)==="one")k+="_one";
    if(!Object.hasOwn(table,k))throw Error("Missing translation "+k);
    return table[k].replaceAll("{n}",()=>typeof n==="number"?new Intl.NumberFormat(lang).format(n):n);
  }
  async function start(init,paint,{endpoint="/api",title="AI Hub",heading="workspace",extension,isBusy=()=>false}={}){

    const host=document.getElementById("language");
    const call=async fields=>{
      const r=await fetch(endpoint,{method:"POST",headers:{Authorization:"Bearer "+token,"Content-Type":"application/json"},body:JSON.stringify({op:"language",...fields})});
      if(!r.ok)throw Error("session");
      return r.json();
    };
    catalog=await (await fetch("/messages.json")).json();
    if(extension){
      const extra=await (await fetch(extension)).json();
      for(const tag of Object.keys(names))Object.assign(catalog[tag],extra[tag]);
    }
    let state;
    try {state=await call({})}catch{}
    choice=state?.language||"auto"; system=state?.system||""; revision=state?.revision||"";
    function apply(){
      lang=choice==="auto"?detect([...(navigator.languages||[]),navigator.language,system]):choice;
      document.documentElement.lang=lang;
      document.title=title+" · "+text(heading);
      for(const attr of ["text","aria-label","placeholder"]){
        document.querySelectorAll("[data-"+attr+"]").forEach(el=>{
          const value=text(el.getAttribute("data-"+attr));
          if(attr==="text")el.textContent=value;else el.setAttribute(attr,value);
        });
      }
    }
    function mount(box,id){
      const pick=document.createElement("select");
      pick.id=id;pick.setAttribute("aria-label",text("language"));
      for(const [key,name] of Object.entries({auto:text("auto")+" · "+names[lang],...names})){
        const option=new Option(name,key);option.lang=key==="auto"?lang:key;pick.add(option);
      }
      pick.value=choice;pick.disabled=pending;pick.onchange=change;
      box.replaceChildren(pick);
      if(id==="languageSelect" && !extension){
        const details=document.createElement("details");
        details.className="supportInfo";
        const summary=document.createElement("summary");
        summary.textContent=text("about");
        details.append(summary);
        for(const line of ["AI Hub Community 0.2.6",text("platform"),text("privacyNotice")]){
          const p=document.createElement("p");p.textContent=line;details.append(p)
        }
        const controls=document.createElement("div");
        controls.className="updates";
        const label=document.createElement("label"),toggle=document.createElement("input");
        toggle.type="checkbox";toggle.id="automaticUpdates";
        label.append(toggle," "+text("updateAuto"));
        const check=document.createElement("button"),hint=document.createElement("span");
        check.type="button";check.textContent=text("updateNow");check.id="checkUpdates";
        hint.role="status";
        controls.append(label,check,hint);
        let timer;
        async function update(action="status"){
          clearTimeout(timer);
          check.disabled=toggle.disabled=true;
          try{
            const s=await call({op:"updates",action});
            if(typeof s.enabled!=="boolean")return;
            if(!controls.isConnected)details.append(controls);
            toggle.checked=s.enabled;
            const state=["now","on"].includes(action)?"checking":s.state;
            hint.textContent=state==="idle"?"":text("update_"+state);
            check.disabled=!s.enabled||["checking","ready"].includes(state);
            if(state==="checking" && details.open)timer=setTimeout(()=>update(),1000);
          }catch{hint.textContent=text("update_failed");check.disabled=false}
          finally{toggle.disabled=false}
        }
        details.ontoggle=()=>{if(details.open)update();else clearTimeout(timer)};
        toggle.onchange=()=>update(toggle.checked?"on":"off");
        check.onclick=()=>update("now");
        box.prepend(details);
        const upgrade=document.createElement("a");
        upgrade.className="upgrade";
        upgrade.textContent=text("upgrade");
        upgrade.href="https://aihub.centurymin.com/"+lang.toLowerCase()+"/#pricing";
        if(navigator.platform.startsWith("Win") && location.hostname==="127.0.0.1"){
          upgrade.addEventListener("click",e=>{
            e.preventDefault();
            window.open("/upgrade#"+token+"."+lang,"_blank","noopener,noreferrer");
          });
        }
        upgrade.target="_blank";
        upgrade.rel="noopener noreferrer";
        box.append(upgrade);
      }
      const info=document.createElement("span");info.role="status";box.append(info);
      if(state?.damaged||state?.error)info.textContent=text("unsaved");
    }
    const dialog=()=>{const el=document.querySelector("#modal .langBox");if(el)mount(el,"dialogLanguage")};
    async function change(e){
      if(pending||document.querySelector('[aria-busy="true"]')|| isBusy()){e.target.value=choice;return}
      const focus=e.target.id;
      pending=true;choice=e.target.value;
      const scroll=[scrollX,scrollY], panel=document.querySelector("aside")?.scrollTop, top=document.querySelector("dialog")?.scrollTop;
      const saving=call({language:choice,revision}).catch(()=>({error:"storage"}));
      apply();mount(host,"languageSelect");
      try{await paint()}finally{
        state=await saving;
        revision=state.revision||revision;pending=false;
        mount(host,"languageSelect");dialog();
        document.getElementById(focus)?.focus({preventScroll:true});
        if(panel)document.querySelector("aside").scrollTop=panel;
        if(top)document.querySelector("dialog").scrollTop=top;
        window.scrollTo(...scroll);
      }
    }
    L.dialog=dialog;
    apply();mount(host,"languageSelect");
    await init();
  }
  return {start,text,detect,get lang(){return lang}};
})();
const T=L.text;
