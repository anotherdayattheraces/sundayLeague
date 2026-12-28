// Draws the career dashboard art (original, vector) and renders it to PNG with headless Chrome.
// Usage: node render_career_art.js   -> writes T_*.png next to this file. Icons are white so Unreal can tint them.
const fs=require('fs'),path=require('path'),os=require('os'),{execFileSync}=require('child_process');
const chrome='C:/Program Files/Google/Chrome/Application/chrome.exe';
const I={
 Home:'<path d="M8 30 32 10 56 30M15 26V54H27V40H37V54H49V26"/>',
 Inbox:'<rect x="8" y="14" width="48" height="36" rx="4"/><path d="M9 17 32 36 55 17"/>',
 Squad:'<circle cx="24" cy="22" r="9"/><path d="M8 52C8 40 15 35 24 35S40 40 40 52"/><path d="M40 14A9 9 0 0 1 40 31M45 37C52 39 56 44 56 52"/>',
 SquadPlanner:'<rect x="9" y="13" width="46" height="42" rx="4"/><path d="M9 25H55M21 8V17M43 8V17M20 39 28 47 44 33"/>',
 Tactics:'<rect x="8" y="10" width="48" height="44" rx="3"/><path d="M32 10V54"/><circle cx="32" cy="32" r="7"/><path d="M8 24H16V40H8M56 24H48V40H56"/>',
 TransferCentre:'<path d="M10 22H50M40 12 50 22 40 32M54 42H14M24 32 14 42 24 52"/>',
 Scouting:'<circle cx="27" cy="27" r="17"/><path d="M40 40 55 55M27 19V35M19 27H35"/>',
 Transfers:'<path d="M14 8H40L52 20V56H14Z M39 9V21H51M22 32H44M22 42H44"/>',
 ClubInformation:'<path d="M32 7 54 14V32C54 45 44 53 32 58 20 53 10 45 10 32V14Z M32 28V44"/><circle cx="32" cy="20" r="1.5"/>',
 ClubVision:'<path d="M5 32C14 18 23 14 32 14S50 18 59 32C50 46 41 50 32 50S14 46 5 32Z"/><circle cx="32" cy="32" r="8"/>',
 Finances:'<path d="M8 55H56M15 55V38M27 55V28M39 55V34M51 55V16M11 24 27 14 38 20 53 7"/>',
 DevelopmentCentre:'<path d="M32 56V30M32 38C32 26 24 20 10 20 10 32 18 38 32 38ZM32 30C32 18 40 10 54 10 54 24 46 30 32 30Z"/>',
 Exit:'<path d="M26 10H10V54H26M24 32H54M42 20 54 32 42 44"/>'};
const svg=(w,h,b)=>`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${b}</svg>`;
const out={};
for(const k in I)out['T_Ico_'+k]=[128,128,`<g transform="scale(2)" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round">${I[k]}</g>`];
out.T_Avatar=[256,256,`<defs><linearGradient id="a" y2="1" x2="0"><stop stop-color="#27477f"/><stop offset="1" stop-color="#10203f"/></linearGradient></defs><rect width="256" height="256" rx="18" fill="url(#a)"/><circle cx="128" cy="100" r="46" fill="#8fa6cc"/><path d="M34 256C34 188 76 162 128 162S222 188 222 256Z" fill="#8fa6cc"/><path d="M104 162 128 196 152 162 142 158H114Z" fill="#dfe8f7"/>`];
// Stadium at night: two-tier stand, floodlights, striped pitch.
let s='';const W=1280,H=560;let r=7;const rnd=()=>(r=(r*16807)%2147483647)/2147483647;
s+=`<defs><linearGradient id="sky" y2="1" x2="0"><stop stop-color="#061027"/><stop offset=".7" stop-color="#173b74"/><stop offset="1" stop-color="#3f74b8"/></linearGradient><linearGradient id="st" y2="1" x2="0"><stop stop-color="#1b3766"/><stop offset="1" stop-color="#0c1c3a"/></linearGradient><linearGradient id="roof" y2="1" x2="0"><stop stop-color="#c9d8ee"/><stop offset="1" stop-color="#5d7599"/></linearGradient><linearGradient id="p" y2="1" x2="0"><stop stop-color="#2f8a4b"/><stop offset="1" stop-color="#0f4a28"/></linearGradient><radialGradient id="gl"><stop stop-color="#fff" stop-opacity=".95"/><stop offset=".25" stop-color="#bcdcff" stop-opacity=".45"/><stop offset="1" stop-color="#7fb6ff" stop-opacity="0"/></radialGradient><clipPath id="pc"><path d="M150 372H1130L1280 560H0Z"/></clipPath></defs><rect width="${W}" height="${H}" fill="url(#sky)"/>`;
for(const x of [120,1160])s+=`<path d="M${x-5} 250 ${x-3} 62H${x+3}L${x+5} 250Z" fill="#4d668c"/><rect x="${x-38}" y="40" width="76" height="34" rx="3" fill="#26405f"/>`+[0,1,2,3].map(i=>`<circle cx="${x-27+i*18}" cy="50" r="6" fill="#fff"/><circle cx="${x-27+i*18}" cy="65" r="6" fill="#fff"/>`).join('');
s+='<path d="M0 214 170 178H1110L1280 214V236H0Z" fill="url(#roof)"/><path d="M0 236H1280V292H0Z" fill="url(#st)"/><path d="M0 292H1280V302H0Z" fill="#9fb4d3"/><path d="M0 302H1280V372H0Z" fill="url(#st)"/>';
for(let y=242;y<366;y+=7){if(y>286&&y<304)continue;for(let x=4;x<W;x+=8)if(rnd()>.25)s+=`<circle cx="${(x+rnd()*3).toFixed(1)}" cy="${y}" r="2.1" fill="${['#e8eefb','#5b8fd8','#35588f','#c94b57','#8299bd','#223d6b'][Math.floor(rnd()*6)]}" opacity=".8"/>`;}
for(let x=80;x<W;x+=160)s+=`<rect x="${x}" y="222" width="4" height="150" fill="#7f95b5" opacity=".55"/>`;
s+='<rect y="366" width="1280" height="194" fill="#0a1730"/><g clip-path="url(#pc)"><rect y="372" width="1280" height="188" fill="url(#p)"/>';
for(let i=0;i<12;i+=2){const a=150+i*81.67,b=i*106.67;s+=`<path d="M${a} 372H${a+81.67}L${b+106.67} 560H${b}Z" fill="#fff" opacity=".07"/>`}
s+='<g fill="none" stroke="#e9f4ee" stroke-width="3" opacity=".85"><path d="M172 384H1108L1246 556H34ZM640 384V560"/><ellipse cx="640" cy="462" rx="118" ry="38"/><path d="M140 425H262L214 500H80M1140 425H1018L1066 500H1200"/></g></g>';
for(const x of [120,1160])s+=`<circle cx="${x}" cy="57" r="190" fill="url(#gl)"/>`;
out.T_Stadium=[W,H,s];
out.T_FadeL=[256,8,'<defs><linearGradient id="f"><stop stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs><rect width="256" height="8" fill="url(#f)"/>'];
out.T_FadeT=[8,256,'<defs><linearGradient id="f" x2="0" y2="1"><stop stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs><rect width="8" height="256" fill="url(#f)"/>'];
out.T_Pitch=[520,568,'<g transform="scale(2)"><rect width="260" height="284" rx="6" fill="#1c5a38"/><path d="M0 0H260V47H0ZM0 95H260V142H0ZM0 189H260V236H0Z" fill="#fff" opacity=".05"/><g fill="none" stroke="#e9f4ee" stroke-width="2" opacity=".55"><path d="M10 10H250V274H10ZM10 142H250M70 10V52H190V10M70 274V232H190V274M104 10V26H156V10M104 274V258H156V274"/><circle cx="130" cy="142" r="30"/></g></g>'];
out.T_PitchTall=[700,900,'<rect width="700" height="900" rx="10" fill="#1c5a38"/><path d="M0 0H700V150H0ZM0 300H700V450H0ZM0 600H700V750H0Z" fill="#fff" opacity=".05"/><g fill="none" stroke="#e9f4ee" stroke-width="3" opacity=".4"><path d="M20 20H680V880H20ZM20 450H680M170 20V150H530V20M170 880V750H530V880M260 20V68H440V20M260 880V832H440V880"/><circle cx="350" cy="450" r="85"/><path d="M285 150A85 85 0 0 0 415 150M285 750A85 85 0 0 1 415 750"/></g>'];
const only=process.argv[2]; // optional: node render_career_art.js T_Pitch
const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'art'));
for(const k in out){if(only&&k!==only)continue;const[w,h,b]=out[k];const f=path.join(tmp,k+'.html');fs.writeFileSync(f,`<body style="margin:0;overflow:hidden">${svg(w,h,b)}`);
 execFileSync(chrome,['--headless=new','--disable-gpu','--hide-scrollbars','--no-first-run','--user-data-dir='+path.join(tmp,'p'),'--default-background-color=00000000',`--window-size=${w},${h}`,'--screenshot='+path.join(__dirname,k+'.png'),'file:///'+f.replace(/\\/g,'/')],{stdio:'ignore'});}
