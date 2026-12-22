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
        for(const line of ["AI Hub Community 0.2.8",text("platform"),text("privacyNotice")]){
          const p=document.createElement("p");p.textContent=line;details.append(p)
        }
const build=details.querySelector("p");
        build.className="releaseVersion";
        const controls=document.createElement("div");
        controls.className="updates";
        const label=document.createElement("label"),toggle=document.createElement("input");
        toggle.type="checkbox";toggle.id="automaticUpdates";
        label.append(toggle," "+text("updateAuto"));
        const button=(key,id)=>{
          const el=document.createElement("button");
          el.type="button";el.id=id;el.textContent=text(key);return el;
        };
        const check=button("updateNow","checkUpdates"),hint=document.createElement("div");
        hint.role="status";
        controls.append(label,check,hint);
        const banner=document.createElement("section"),info=document.createElement("div"),
          heading=document.createElement("strong"),detail=document.createElement("div"),
          restart=button("updateInstall","restartUpdate"),later=button("updateLater","deferUpdate");
        banner.className="releaseBar";banner.hidden=true;
        info.role="status";info.append(heading,detail);banner.append(info,restart,later);
        box.prepend(banner);
        const show=button("updateInstall","showUpdate");
        controls.append(show);show.hidden=true;
        let timer, target="", running=false, paused=false;
        const deferred="aihub.defer";
        let sequence=0;
        function present(s){
          toggle.checked=s.enabled;
          const state=s.state;
          const ready=state==="ready" && !!s.target;
          target=s.target||"";
          if(s.version)build.textContent="AI Hub Community "+s.version;
          hint.textContent=state==="idle"?"":text("update_"+state);
          check.disabled=!s.enabled||state==="checking";
          check.hidden=ready;
          show.hidden=!ready;
          if(!ready && state==="ready"){
            hint.textContent=text("updateLegacy");
            check.hidden=true;
          }
          if(state==="failed"||state==="modified")hint.className="problem";
          else hint.className="";
          if(!paused){
            banner.hidden=!ready||sessionStorage.getItem(deferred)===target;
            if(ready){
              heading.textContent="AI Hub  "+s.version+"  →  "+target;
              detail.textContent=text("update_ready");
              if(s.status==="blocked")detail.textContent=text("updateBlocked");
            }
            if(s.updated && !ready && !sessionStorage.getItem("updated."+s.version)){
              sessionStorage.setItem("updated."+s.version,"1");
              banner.hidden=false;
              restart.hidden=true;
              heading.textContent="AI Hub "+s.version;
              detail.textContent=text("updateDone");
              later.textContent=text("updateOK");
              paused=true;
            }
          }
        }
        async function update(action="status"){
          if(!box.contains(banner)||running)return;
          if(action==="status" && (document.hidden || !sessionStorage.getItem("access"))){
            if(sessionStorage.getItem("access"))timer=setTimeout(()=>update(),2500);
            return;
          }
          const serial=++sequence;
          clearTimeout(timer);
          toggle.disabled=check.disabled=true;
          try{
            const s=await call({op:"updates",action});
            if(typeof s.enabled!=="boolean" || running || serial!==sequence || !box.contains(banner))return;
            if(!controls.isConnected)build.after(controls);
            if(action!=="status"){paused=false;restart.hidden=false;later.textContent=text("updateLater")}
            present(s);
            if(s.enabled && !paused && s.state!=="ready"){
              timer=setTimeout(()=>update(),s.state==="checking"?950:15000);
            }
          }catch{hint.textContent=text("update_failed");check.disabled=false}
          finally{if(serial===sequence&&!running)toggle.disabled=false}
        }
        show.onclick=()=>{
          sessionStorage.removeItem(deferred);paused=false;details.open=false;
          banner.hidden=restart.hidden=false;restart.focus();
        };
        later.onclick=()=>{
          if(target)sessionStorage.setItem(deferred,target);
          banner.hidden=true;paused=false;restart.hidden=false;
          later.textContent=text("updateLater");
          summary.focus({preventScroll:true});
        };
        restart.onclick=async()=>{
          if(running||!target)return;
          if(isBusy()||pending||document.querySelector('dialog[open],[aria-busy="true"]')){
            detail.textContent=text("updateBusy");return;
          }
          clearTimeout(timer);running=paused=true;
          ++sequence;
          restart.disabled=later.disabled=toggle.disabled=check.disabled=show.disabled=true;
          document.getElementById("shell").inert=true;
          pick.disabled=true;details.open=false;
          banner.setAttribute("aria-busy","true");
          restart.textContent=text("updateApplying");
          detail.textContent=text("updateWait");
          try{
            const s=await call({op:"updates",action:"restart",target});
            if(s.state==="native"){sessionStorage.removeItem("access");return}
            if(s.state==="restarted" && /^http:\/\/127\.0\.0\.1:\d{1,5}\/#[A-Za-z0-9_-]{43}$/.test(s.url)){
              sessionStorage.removeItem("access");
              location.replace(s.url);return;
            }
            const msg={blocked:"updateBlocked",busy:"updateBusy",modified:"update_modified",repair:"updateRepair",reopen:"updateReopen"};
            detail.textContent=text(msg[s.state]||"update_failed");
            if(s.state==="repair"||s.state==="reopen"){
              restart.hidden=true;later.hidden=true;banner.removeAttribute("aria-busy");return;
            }
            if(!["blocked","busy"].includes(s.state)){
              target="";restart.hidden=true;show.hidden=true;check.hidden=false;
            }
          }catch{detail.textContent=text("updateReopen")}
          document.getElementById("shell").inert=false;
          pick.disabled=running=restart.disabled=later.disabled=toggle.disabled=check.disabled=show.disabled=false;
          banner.removeAttribute("aria-busy");
          restart.textContent=text("updateInstall");
        };
        details.ontoggle=()=>{if(details.open)update()};
        toggle.onchange=()=>update(toggle.checked?"on":"off");
        check.onclick=()=>update("now");
        box.append(details);
        if(navigator.platform.startsWith("Win") && token)update();

        const upgrade=document.createElement("a");
        upgrade.className="upgrade";
        upgrade.textContent=text("upgrade");
        upgrade.href="https://aihub.centurymin.com/"+lang.toLowerCase()+"/#pricing";
        if(navigator.platform.startsWith("Win") && location.hostname==="127.0.0.1"){
          upgrade.addEventListener("click",async e=>{
            e.preventDefault();
            if(window.chrome?.webview){
              if(upgrade.dataset.running)return;
              upgrade.dataset.running="1";upgrade.textContent=text("waitPro");
              try{
                const s=await call({op:"upgrade",action:"tryOpen"});
                if(s.native)return;
                if(s.login){window.chrome.webview.postMessage("activatePro");return}
                if(s.url && /^http:\/\/127\.0\.0\.1:\d{1,5}\/#[A-Za-z0-9_-]{43}$/.test(s.url)){
                  window.chrome.webview.postMessage("activatePro");return;
                }
                throw Error();
              }catch{info.textContent=text("failPro")}
              finally{delete upgrade.dataset.running;upgrade.textContent=text("upgrade")}
              return;
            }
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
