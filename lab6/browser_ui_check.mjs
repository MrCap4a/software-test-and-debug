import {spawn} from 'node:child_process';
import fs from 'node:fs/promises';
import path from 'node:path';
import os from 'node:os';
const out=process.argv[2]; const url=process.argv[3] ?? 'http://127.0.0.1:18766/';
const edge='C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe';
const profile=await fs.mkdtemp(path.join(os.tmpdir(),'testing-lab6-edge-'));
const child=spawn(edge,['--headless=new','--remote-debugging-port=0',`--user-data-dir=${profile}`,'--no-first-run','--disable-extensions','--disable-background-networking','about:blank'],{windowsHide:true,stdio:'ignore'});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
let sock; const records=[];
try {
 let port; for(let i=0;i<80;i++){try{port=(await fs.readFile(path.join(profile,'DevToolsActivePort'),'utf8')).split(/\r?\n/)[0];break}catch{await sleep(250)}}
 if(!port)throw Error('Edge debugging port unavailable');
 const targets=await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();const page=targets.find(t=>t.type==='page');
 sock=new WebSocket(page.webSocketDebuggerUrl);await new Promise((resolve,reject)=>{sock.addEventListener('open',resolve,{once:true});sock.addEventListener('error',reject,{once:true})});
 let seq=0,pending=new Map(),status=0;
 sock.addEventListener('message',e=>{const m=JSON.parse(e.data);if(m.id){const p=pending.get(m.id);if(p){pending.delete(m.id);m.error?p.reject(Error(JSON.stringify(m.error))):p.resolve(m.result)}}else if(m.method==='Network.responseReceived'&&m.params.type==='Document'){status=m.params.response.status}});
 function cmd(method,params={}){return new Promise((resolve,reject)=>{const id=++seq;pending.set(id,{resolve,reject});sock.send(JSON.stringify({id,method,params}))})}
 async function js(expression){return (await cmd('Runtime.evaluate',{expression,returnByValue:true})).result.value}
 async function wait(expr){for(let i=0;i<50;i++){if(await js(expr))return;await sleep(150)}throw Error('Timeout '+expr)}
 async function click(sel){let rect=await js(`(()=>{const r=document.querySelector(${JSON.stringify(sel)}).getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2}})()`);await cmd('Input.dispatchMouseEvent',{type:'mousePressed',x:rect.x,y:rect.y,button:'left',clickCount:1});await cmd('Input.dispatchMouseEvent',{type:'mouseReleased',x:rect.x,y:rect.y,button:'left',clickCount:1})}
 async function fill(sel,value){await click(sel);await cmd('Input.dispatchKeyEvent',{type:'keyDown',key:'a',code:'KeyA',modifiers:2,windowsVirtualKeyCode:65});await cmd('Input.dispatchKeyEvent',{type:'keyUp',key:'a',code:'KeyA',modifiers:2,windowsVirtualKeyCode:65});await cmd('Input.insertText',{text:value})}
 async function shot(name){await sleep(180);const result=await cmd('Page.captureScreenshot',{format:'png',captureBeyondViewport:false});await fs.writeFile(path.join(out,name),Buffer.from(result.data,'base64'))}
 await cmd('Page.enable');await cmd('Network.enable');await cmd('Emulation.setDeviceMetricsOverride',{width:720,height:540,deviceScaleFactor:1.3,mobile:false});await cmd('Page.navigate',{url});await wait('document.readyState===\'complete\'&&!!document.querySelector(\'#speed\')');await shot('browser-initial.png');records.push({case:'initial',http:status,actual:'form with speed and time'});
 async function check(speed,time,expected,name){await fill('#speed',speed);await fill('#time',time);await click('button[type=submit]');await wait(expected);await shot(name);records.push({case:name,speed,time,http:status,height:await js("document.querySelector('#height')?.textContent ?? null"),duration:await js("document.querySelector('#duration')?.textContent ?? null"),error:await js("document.querySelector('[role=alert]')?.textContent ?? null")})}
 await check('20','2',"document.querySelector('#height')?.textContent==='20.38' && document.querySelector('#duration')?.textContent==='4.08'",'browser-valid.png');
 await check('0','2',"document.querySelector('[role=alert]')?.textContent.includes('Скорость') && !document.querySelector('#height')",'browser-invalid.png');
 await check('100','0',"document.querySelector('#height')?.textContent==='0.00' && document.querySelector('#duration')?.textContent==='20.39'",'browser-boundary.png');
 if(records[0].http!==200||records[1].http!==200||records[2].http!==400||records[3].http!==200)throw Error('Unexpected HTTP: '+JSON.stringify(records));
 await fs.writeFile(path.join(out,'browser-ui-results.json'),JSON.stringify(records,null,2));console.log(JSON.stringify(records,null,2));await cmd('Browser.close').catch(()=>{});
}finally{sock?.close();if(child.exitCode===null)child.kill()}
