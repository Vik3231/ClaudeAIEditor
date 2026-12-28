const ST=["Massachusetts","New Jersey","Florida","Idaho","Virginia","Connecticut","Colorado","New Mexico","Pennsylvania","Washington"];
const GRID=`<div style="display:grid;grid-template-columns:1fr 1fr;gap:6px 18px">${ST.map(s=>`<div style="display:flex;align-items:center;gap:10px;font:800 36px Inter;color:#0b2a5b;padding:4px 0"><b style="width:34px;height:34px;border-radius:50%;background:#0a58d0;color:#fff;font:900 22px Inter;display:flex;align-items:center;justify-content:center;flex:none">✓</b>${s}</div>`).join('')}</div>`;
window.CFGDATA={dur:55.1,cardTop:815,capTop:1120,capOff:99,capHide:[[0,7.3],[49.7,52.6]],els:[
 {t0:-1,t1:5.5,cls:'top',html:'<span>Only for drivers in<br>these 10 states</span>'},
 {t0:5.55,t1:7.3,cls:'top',html:'<span>Apply before the<br>end of this week</span>'},
 {t0:-1,t1:7.3,cls:'card',st:'padding:20px 26px',html:GRID},
 {t0:14.55,t1:17.2,cls:'card',html:`<div class="lab">What she was paying</div><div class="big" style="font-size:72px">$340<span style="font-size:44px;color:#555"> / month</span></div>`},
 {t0:20.2,t1:22.15,cls:'card',html:`<div class="lab">Her office</div><div class="big">Half of them have<br>already done it</div>`},
 {t0:25.85,t1:30.75,cls:'card',html:`<div class="lab">How it works · Step 1</div><div class="big">No accidents in the last 5 years?</div><div class="ok" data-t="29.95">✓ You could qualify</div>`},
 {t0:30.85,t1:35.3,cls:'card',html:`<div class="lab">Step 2</div><div class="big">Enter your car</div><div class="ok" style="color:#0a58d0" data-t="32.75">⏱ About 2 minutes</div>`},
 {t0:37.35,t1:42.15,cls:'card',html:`<div class="lab">Her monthly price</div><div class="rowp"><span class="k">Before</span><span data-strike="39.0">$340/month</span></div><div class="rowp" data-t="39.0" style="border-top:3px solid #eee"><span class="k">Now</span><span style="color:#13803b;font-size:64px">$59/month</span></div>`},
 {t0:42.25,t1:43.8,cls:'card',html:`<div style="display:flex;align-items:center;gap:24px"><div style="width:110px;height:110px;border-radius:50%;background:#13803b;color:#fff;font:900 64px Inter;display:flex;align-items:center;justify-content:center;flex:none">✓</div><div><div class="lab" style="color:#13803b">You can trust it</div><div class="big">State-approved</div></div></div>`},
 {t0:43.85,t1:49.6,cls:'card',html:`<div class="lab">Why it costs less</div><div class="big">No agent in the middle</div><div class="ok" data-t="45.6">✓ $0 commission</div><div class="ok" style="margin-top:4px" data-t="46.55">✓ $0 agent fees</div>`},
 {t0:49.7,t1:52.6,cls:'top',html:'<span>Is your state on the list?</span>'},
 {t0:49.75,t1:52.6,cls:'card',st:'padding:20px 26px',html:GRID},
 {t0:52.65,t1:56,cls:'top',html:'<span>Check before the<br>week ends</span>'},
 {t0:52.7,t1:56,cls:'card',st:'text-align:center',html:`<div class="big" style="font-size:50px">Tap the button below<br>to check your state</div><div class="bob" style="font:900 80px/1 Inter;color:#0a58d0;margin-top:4px">↓</div>`},
]};
