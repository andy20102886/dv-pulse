#!/usr/bin/env python3
"""Tiny zero-dependency service for the DeployVera free container (0.5 vCPU / 512 MB).

Endpoints:
  GET /          -> small HTML status page
  GET /healthz   -> {"ok": true}
  GET /api/info  -> JSON runtime info (hostname, uptime, memory, request count)
"""
import json
import os
import platform
import socket
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

STARTED = time.time()
STARTED_ISO = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
HOST = socket.gethostname()
REQUESTS = 0


def mem_mb():
    try:
        with open("/proc/self/status", encoding="utf-8") as f:
            for line in f:
                if line.startswith("VmRSS:"):
                    return round(int(line.split()[1]) / 1024, 1)
    except OSError:
        pass
    return None


def info():
    return {
        "service": "dv-pulse",
        "ok": True,
        "hostname": HOST,
        "started_at": STARTED_ISO,
        "uptime_seconds": int(time.time() - STARTED),
        "python": platform.python_version(),
        "rss_mb": mem_mb(),
        "requests": REQUESTS,
        "server_time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }


PAGE = """<!doctype html>
<html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>dv-pulse · DeployVera</title>
<style>
 body{{font-family:system-ui,-apple-system,"Segoe UI",sans-serif;background:#0b1220;color:#e6edf7;margin:0;padding:32px}}
 .wrap{{max-width:680px;margin:0 auto}}
 h1{{font-size:20px;margin:0 0 4px}} .sub{{color:#8b98ad;font-size:13px;margin-bottom:22px}}
 .card{{background:#131c2e;border:1px solid #1f2d47;border-radius:14px;padding:20px;margin-bottom:14px}}
 .row{{display:flex;justify-content:space-between;padding:8px 0;border-bottom:1px dashed #1f2d47;font-size:14px}}
 .row:last-child{{border:0}} .k{{color:#8b98ad}} .v{{font-family:Consolas,Menlo,monospace}}
 .dot{{display:inline-block;width:8px;height:8px;border-radius:50%;background:#22c55e;margin-right:8px}}
 a{{color:#7ab8ff;text-decoration:none}}
</style></head><body><div class="wrap">
<h1><span class="dot"></span>dv-pulse</h1>
<div class="sub">DeployVera 免费容器 · 0.5 vCPU / 512 MB · 零依赖 Python 服务</div>
<div class="card" id="box">加载中…</div>
<div class="card" style="font-size:13px;color:#8b98ad">
 接口：<a href="/healthz">/healthz</a> · <a href="/api/info">/api/info</a><br>
 本地时间：<span id="clock">--</span>
</div>
</div>
<script>
async function tick(){{
  try{{
    const r=await fetch('/api/info',{{cache:'no-store'}}); const d=await r.json();
    const up=d.uptime_seconds, h=Math.floor(up/3600), m=Math.floor(up%3600/60), s=up%60;
    document.getElementById('box').innerHTML=`
      <div class="row"><span class="k">状态</span><span class="v">✅ ok</span></div>
      <div class="row"><span class="k">主机名</span><span class="v">${{d.hostname}}</span></div>
      <div class="row"><span class="k">启动时间(UTC)</span><span class="v">${{d.started_at}}</span></div>
      <div class="row"><span class="k">已运行</span><span class="v">${{h}}h ${{m}}m ${{s}}s</span></div>
      <div class="row"><span class="k">Python</span><span class="v">${{d.python}}</span></div>
      <div class="row"><span class="k">进程内存 RSS</span><span class="v">${{d.rss_mb}} MB</span></div>
      <div class="row"><span class="k">累计请求</span><span class="v">${{d.requests}}</span></div>
      <div class="row"><span class="k">服务器时间(UTC)</span><span class="v">${{d.server_time_utc}}</span></div>`;
  }}catch(e){{ setTimeout(tick,3000); return; }}
  document.getElementById('clock').textContent=new Date().toLocaleString();
}}
tick(); setInterval(tick,5000);
</script></body></html>"""


class Handler(BaseHTTPRequestHandler):
    server_version = "dv-pulse/1.0"

    def log_message(self, fmt, *args):
        print("%s %s" % (self.address_string(), fmt % args), flush=True)

    def _send(self, code, body, ctype):
        raw = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        global REQUESTS
        REQUESTS += 1
        path = self.path.split("?", 1)[0]
        if path == "/":
            self._send(200, PAGE, "text/html; charset=utf-8")
        elif path == "/healthz":
            self._send(200, json.dumps({"ok": True}), "application/json; charset=utf-8")
        elif path == "/api/info":
            self._send(200, json.dumps(info(), ensure_ascii=False), "application/json; charset=utf-8")
        else:
            self._send(404, json.dumps({"ok": False, "error": "not_found"}), "application/json; charset=utf-8")

    def do_HEAD(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()


def main():
    port = int(os.environ.get("PORT", "3000"))
    srv = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print("dv-pulse listening on 0.0.0.0:%d host=%s" % (port, HOST), flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
