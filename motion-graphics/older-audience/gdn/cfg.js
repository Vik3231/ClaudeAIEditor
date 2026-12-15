const P=(s,t)=>`<div class="pill" data-t="${t}"><b>✓</b>${s}</div>`;
const ST=["Massachusetts","New Jersey","Colorado","Florida","Virginia"];
window.CFGDATA={dur:40.92,capOff:99,capHide:[[0,5.5],[35.84,38.45]],els:[
 {t0:-1,t1:5.5,cls:"top",html:'<span>Only for drivers in<br>these 5 states</span>'},
 {t0:-1,t1:5.5,cls:"card",st:"top:690px",html:`<div class="pills">${ST.map((s,i)=>P(s,-1)).join('')}</div>`},
 {t0:9.2,t1:11.15,cls:'card',html:`<div class="lab">Her car insurance</div><div class="big">Almost <span style="color:#13803b">$300 less</span><br>every month</div>`},
 {t0:11.25,t1:15.35,cls:'card',html:`<div class="lab">Step 1</div><div class="big">No accidents in the last 5 years?</div><div class="ok" data-t="14.3">✓ You probably qualify</div>`},
 {t0:15.45,t1:18.2,cls:'card',html:`<div class="lab">Step 2</div><div class="big">Enter your car</div><div class="ok" style="color:#0a58d0" data-t="17.25">⏱ About 2 minutes</div>`},
 {t0:20.05,t1:26.3,cls:'card',html:`<div class="lab">Why it costs less</div><div class="big">No agent in the middle</div><div class="ok" data-t="21.9">✓ $0 commission</div><div class="ok" style="margin-top:4px" data-t="23.0">✓ $0 agent fees</div>`},
 {t0:28.0,t1:30.35,cls:'card',html:`<div style="display:flex;align-items:center;gap:24px"><div style="width:110px;height:110px;border-radius:50%;background:#13803b;color:#fff;font:900 64px Inter;display:flex;align-items:center;justify-content:center;flex:none">✓</div><div><div class="lab" style="color:#13803b">You can trust it</div><div class="big">State-approved website</div></div></div>`},
 {t0:31.3,t1:35.75,cls:'card',html:`<div class="lab">Her monthly price</div><div class="rowp"><span class="k">Before</span><span data-strike="33.25">$340/month</span></div><div class="rowp" data-t="33.25" style="border-top:3px solid #eee"><span class="k">Now</span><span style="color:#13803b;font-size:64px">$59/month</span></div>`},
 {t0:35.84,t1:38.45,cls:'top',html:'<span>Is your state on the list?</span>'},
 {t0:35.9,t1:38.45,cls:'card',st:'top:690px',html:`<div class="pills">${ST.map((s,i)=>P(s,36.0+i*.15)).join('')}</div>`},
 {t0:38.5,t1:41.5,cls:'top',html:'<span>Check before the<br>week ends</span>'},
 {t0:38.55,t1:41.5,cls:'card',st:'text-align:center',html:`<div class="big" style="font-size:50px">Tap the button below<br>to check your state</div><div class="bob" style="font:900 90px Inter;color:#0a58d0;margin-top:6px">↓</div>`},
]};
