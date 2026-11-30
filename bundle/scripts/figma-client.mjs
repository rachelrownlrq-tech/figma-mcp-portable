// Portable MCP stdio client for aiconnect-figma-mcp.
// Server path is resolved relative to this script, so the whole figma-mcp/
// folder can be copied to any machine without editing this file.
//
// Usage (run with the bundled node, or any node >= 18):
//   node figma-client.mjs list
//   FIGMA_CHANNEL=abcd1234 node figma-client.mjs probe
//   FIGMA_CHANNEL=abcd1234 node figma-client.mjs call payload.json
//   FIGMA_CHANNEL=abcd1234 node figma-client.mjs calls payload.json
//   FIGMA_CHANNEL=abcd1234 node figma-client.mjs snapshot out.png [nodeId] [scale]
//   FIGMA_CHANNEL=abcd1234 node figma-client.mjs export out.png nodeId [scale]
//
// Notes:
//   - relay is hosted by the MCP server itself on ws://localhost:3055;
//     no separate relay process is required.
//   - channel codes drift on reconnect: discover with `channels` mode.
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import fs from 'node:fs';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, '..');
const SERVER = path.join(ROOT, 'node_modules', 'aiconnect-figma-mcp', 'dist', 'server.js');
if (!fs.existsSync(SERVER)) {
  console.error('SERVER NOT FOUND:', SERVER);
  process.exit(2);
}
const child = spawn(process.execPath, [SERVER], { stdio: ['pipe', 'pipe', 'pipe'] });

let buf = '';
const pending = new Map();
let nextId = 1;

child.stdout.on('data', (chunk) => {
  buf += chunk.toString('utf8');
  let i;
  while ((i = buf.indexOf('\n')) >= 0) {
    const line = buf.slice(0, i).trim();
    buf = buf.slice(i + 1);
    if (!line) continue;
    let msg;
    try { msg = JSON.parse(line); } catch { continue; }
    if (msg.id !== undefined && pending.has(String(msg.id))) {
      const p = pending.get(String(msg.id));
      pending.delete(String(msg.id));
      p.resolve(msg);
    }
  }
});
let stderrLog = '';
child.stderr.on('data', (d) => { stderrLog += d.toString('utf8'); });

function send(method, params, notification = false) {
  return new Promise((resolve, reject) => {
    const id = nextId++;
    const payload = { jsonrpc: '2.0', method, params };
    if (!notification) payload.id = id;
    const timer = setTimeout(() => {
      if (pending.has(String(id))) {
        pending.delete(String(id));
        reject(new Error('timeout: ' + method));
      }
    }, 180000);
    if (!notification) {
      pending.set(String(id), {
        resolve: (m) => { clearTimeout(timer); resolve(m); },
        reject,
      });
    }
    child.stdin.write(JSON.stringify(payload) + '\n');
    if (notification) { clearTimeout(timer); resolve(null); }
  });
}

function pretty(res) {
  if (!res) return 'null';
  if (res.error) return JSON.stringify(res.error, null, 2);
  const r = res.result;
  if (r && r.content && Array.isArray(r.content)) {
    return r.content.map((c) => c.text ?? JSON.stringify(c)).join('\n');
  }
  return JSON.stringify(r, null, 2);
}
function parseCall(res) { try { return JSON.parse(pretty(res)); } catch { return null; } }

async function joinChannel(wantedChannel) {
  for (let i = 0; i < 25; i++) {
    const r = await send('tools/call', {
      name: 'join_channel',
      arguments: wantedChannel ? { channel: wantedChannel } : {},
    });
    const t = pretty(r);
    if (!/Not connected|Failed|Error|error/i.test(t)) return true;
    await new Promise((rr) => setTimeout(rr, 350));
  }
  return false;
}

function extractImage(res) {
  const parts = res?.result?.content || [];
  for (const c of parts) {
    if (c.type === 'image' && c.data) return c.data;
    if (c.type === 'text') {
      try {
        const j = JSON.parse(c.text);
        if (j.data && j.mimeType && j.mimeType.startsWith('image/')) return j.data;
      } catch { /* ignore */ }
    }
  }
  return null;
}

async function main() {
  const mode = process.argv[2] || 'probe';
  const init = await send('initialize', {
    protocolVersion: '2024-11-05',
    capabilities: {},
    clientInfo: { name: 'wb-figma-portable-client', version: '1.0.0' },
  });
  if (init.error) { console.error('INIT ERROR', JSON.stringify(init.error)); process.exit(1); }
  await send('notifications/initialized', {}, true);

  if (mode === 'list') {
    const res = await send('tools/list', {});
    fs.writeFileSync(path.join(ROOT, 'figma-tools.json'), JSON.stringify(res.result, null, 2), 'utf8');
    console.log('TOOL COUNT:', res.result?.tools?.length);
    console.log((res.result?.tools || []).map((t) => t.name).join('\n'));
    child.kill(); process.exit(0);
  }

  const wantedChannel = process.env.FIGMA_CHANNEL || '';
  const joined = await joinChannel(wantedChannel);
  process.stderr.write('[CHANNEL] ' + (wantedChannel || 'auto') + ' joined=' + joined + '\n');

  if (mode === 'channels') {
    // After joining, get_status reports the active channel / connections.
    const s = parseCall(await send('tools/call', { name: 'get_status', arguments: {} }));
    console.log(JSON.stringify(s, null, 2));
  } else if (mode === 'probe' || mode === 'whoami') {
    const s = parseCall(await send('tools/call', { name: 'get_status', arguments: {} }));
    const d = parseCall(await send('tools/call', { name: 'get_document_info', arguments: {} }));
    console.log('=== STATUS ===\n' + JSON.stringify(s, null, 2));
    console.log('=== DOCUMENT ===\n' + JSON.stringify(d, null, 2));
  } else if (mode === 'call') {
    const p = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
    console.log(pretty(await send('tools/call', { name: p.name, arguments: p.arguments || {} })));
  } else if (mode === 'calls') {
    const list = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
    for (const p of list) {
      console.log('\n### ' + p.name + '\n' + pretty(await send('tools/call', { name: p.name, arguments: p.arguments || {} })));
    }
  } else if (mode === 'snapshot' || mode === 'export') {
    const outPath = process.argv[3];
    let res;
    if (mode === 'snapshot') {
      const nodeId = process.argv[4];
      const scale = Number(process.argv[5] || 1);
      const args = { scale };
      if (nodeId) args.nodeId = nodeId;
      res = await send('tools/call', { name: 'get_page_snapshot', arguments: args });
    } else {
      const nodeId = process.argv[4];
      const scale = Number(process.argv[5] || 1);
      res = await send('tools/call', { name: 'export_node_as_image', arguments: { nodeId, format: 'PNG', scale } });
    }
    const b64 = extractImage(res);
    if (!b64) console.log('NO IMAGE. Raw:\n' + pretty(res).slice(0, 1200));
    else { fs.writeFileSync(outPath, Buffer.from(b64, 'base64')); console.log('SAVED ' + outPath); }
  } else {
    console.error('Unknown mode:', mode);
    child.kill(); process.exit(1);
  }
  if (stderrLog.trim()) fs.writeFileSync(path.join(ROOT, 'figma-client-stderr.log'), stderrLog, 'utf8');
  child.kill(); process.exit(0);
}

main().catch((e) => {
  console.error('ERR', e.stack);
  if (stderrLog.trim()) console.error(stderrLog.slice(-2000));
  child.kill(); process.exit(1);
});
