// Finds the browser and a WebSocket client. setup.sh puts both in .tools on a machine that lacks them.
import fs from 'fs';import os from 'os';import path from 'path';import {createRequire} from 'module';import {fileURLToPath} from 'url';
export const ROOT=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
export const CHROME=[process.env.CHROME,ROOT+'/.tools/chrome-headless-shell-linux64/chrome-headless-shell','/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','/usr/bin/google-chrome'].find(f=>f&&fs.existsSync(f));
if(!CHROME)throw Error('No Chrome found. Run ./setup.sh, or set CHROME to its path.');
export const PROF=fs.mkdtempSync(path.join(os.tmpdir(),'tuna-'));
export const WebSocket=globalThis.WebSocket??createRequire(import.meta.url)(ROOT+'/.tools/ws');
fs.mkdirSync(ROOT+'/test/shots',{recursive:true});
if(process.platform=='linux')process.env.DBUS_SESSION_BUS_ADDRESS='/dev/null'; // over SSH the desktop bus never answers and Chrome hangs on the first page
