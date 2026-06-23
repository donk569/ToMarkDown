#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ToMarkDown — 文档转 Markdown 可视化工具
基于 Microsoft MarkItDown，提供浏览器拖拽界面
支持: PDF / DOCX / PPTX / XLSX / HTML / EPUB / 图片 / 音频 / ZIP 等
"""
import http.server
import json
import os
import sys
import tempfile
import threading
import urllib.parse
import webbrowser
from pathlib import Path

PORT = 8765
ROOT = Path(__file__).parent.resolve()
OUTPUT_DIR = ROOT / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

try:
    from markitdown import MarkItDown

    MD = MarkItDown()
    HAS_MD = True
except ImportError:
    HAS_MD = False
    MD = None

HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>ToMarkDown</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:'Segoe UI',system-ui,sans-serif;background:#0f1923;min-height:100vh;color:#c8d6e5}
.container{max-width:820px;margin:0 auto;padding:30px 20px}
h1{text-align:center;font-size:26px;margin-bottom:6px;color:#e8edf2}
.subtitle{text-align:center;color:#6b7d95;font-size:14px;margin-bottom:24px}
.dropzone{border:2px dashed #2a3f5a;border-radius:14px;padding:44px 24px;text-align:center;background:rgba(255,255,255,0.02);transition:all .25s;cursor:pointer;margin-bottom:14px}
.dropzone.dragover{border-color:#42a5f5;background:rgba(66,165,245,0.06)}
.dropzone .icon{font-size:48px;margin-bottom:10px}
.dropzone .hint{font-size:13px;color:#4a5f78}
.dropzone input{display:none}
.btn-row{display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin-bottom:18px}
.btn{padding:10px 22px;border:none;border-radius:10px;font-size:14px;font-weight:600;cursor:pointer;transition:all .2s}
.btn-primary{background:#1565c0;color:#fff}
.btn-primary:hover{background:#1976d2}
.btn-secondary{background:rgba(255,255,255,0.05);color:#a0b5ce;border:1px solid #253550}
.btn-secondary:hover{background:rgba(255,255,255,0.1)}
.btn-success{background:#1b5e20;color:#fff}
.btn-success:hover{background:#2e7d32}
.btn-danger{background:#a71d2a;color:#fff}
.btn-danger:hover{background:#c62828}
.btn:disabled{opacity:0.4;cursor:not-allowed}
.file-item{display:flex;align-items:center;gap:10px;padding:10px 14px;margin-bottom:5px;background:rgba(255,255,255,0.03);border:1px solid #192535;border-radius:10px}
.file-item .ext{padding:3px 9px;border-radius:5px;font-size:11px;font-weight:700;background:rgba(66,165,245,0.12);color:#64b5f6}
.file-item .name{flex:1;font-size:14px;word-break:break-all}
.file-item .del{color:#e57373;cursor:pointer;font-size:18px;padding:4px 8px;border-radius:6px}
.file-item .del:hover{background:rgba(229,115,115,0.15)}
.result-item{display:flex;align-items:center;gap:10px;padding:10px 14px;margin-bottom:4px;background:rgba(255,255,255,0.02);border:1px solid #192535;border-radius:10px;font-size:14px}
.result-item.ok{border-left:4px solid #4caf50}
.result-item.err{border-left:4px solid #f44336}
.result-item .icon{font-size:18px}
.result-item .text{flex:1}
.result-item .text small{display:block;font-size:12px;color:#5a6d8a;margin-top:3px}
.result-item .act{color:#64b5f6;text-decoration:none;font-size:20px;padding:6px 10px;border-radius:8px}
.result-item .act:hover{background:rgba(100,181,246,0.15)}
.progress-wrap{display:none;margin-bottom:18px}
.progress-wrap.show{display:block}
.progress-bar{height:6px;border-radius:3px;background:rgba(255,255,255,0.06);overflow:hidden}
.progress-bar .fill{height:100%;border-radius:3px;background:linear-gradient(90deg,#1565c0,#42a5f5);transition:width .3s;width:0%}
.progress-text{font-size:13px;color:#6b7d95;text-align:center;margin-top:8px}
.footer{text-align:center;margin-top:26px;padding-top:16px;border-top:1px solid #192535;color:#4a5f78;font-size:12px}
.footer a{color:#64b5f6;text-decoration:none}
</style>
</head>
<body>
<div class="container">
<h1>📄 ToMarkDown</h1>
<div class="subtitle">拖拽文档 → 一键转 Markdown · 基于 Microsoft MarkItDown</div>
<div class="dropzone" id="dropzone" ondragover="onDragOver(event)" ondragleave="onDragLeave(event)" ondrop="onDrop(event)" onclick="document.getElementById('fileInput').click()">
  <div class="icon">📥</div>
  <div class="hint">拖拽文件或文件夹到此处，或点击选择文件</div>
  <input type="file" id="fileInput" multiple onchange="onFileSelect(event)">
</div>
<div class="btn-row">
  <button class="btn btn-primary" onclick="pickFiles()">📎 选择文件</button>
  <button class="btn btn-secondary" onclick="pickFolder()">📂 选择文件夹</button>
  <button class="btn btn-danger" id="clearBtn" style="display:none" onclick="clearAll()">清空</button>
  <button class="btn btn-success" id="convertBtn" style="display:none" onclick="startConvert()">🚀 开始转换</button>
</div>
<div class="file-list" id="fileList"></div>
<div class="progress-wrap" id="progressWrap">
  <div class="progress-bar"><div class="fill" id="progressFill"></div></div>
  <div class="progress-text" id="progressText"></div>
</div>
<div id="results"></div>
<div class="footer">
  基于 <a href="https://github.com/microsoft/markitdown" target="_blank">Microsoft MarkItDown</a>
  · 结果保存在 <b>output/</b>
  · <a href="/api/open-output" target="_blank">📁 打开输出文件夹</a>
</div>
</div>
<script>
let files=[];
const el=id=>document.getElementById(id);
function onDragOver(e){e.preventDefault();e.stopPropagation();el('dropzone').classList.add('dragover')}
function onDragLeave(e){e.preventDefault();e.stopPropagation();el('dropzone').classList.remove('dragover')}
function onDrop(e){
  e.preventDefault();e.stopPropagation();
  el('dropzone').classList.remove('dragover');
  if(!e.dataTransfer.items)return;
  let tasks=[];
  for(let item of e.dataTransfer.items){
    let entry=item.webkitGetAsEntry?item.webkitGetAsEntry():null;
    if(entry)tasks.push(scanEntry(entry));
    else if(item.kind==='file')tasks.push(Promise.resolve([item.getAsFile()]));
  }
  Promise.all(tasks).then(r=>addFiles(r.flat()));
}
function scanEntry(entry){
  if(entry.isFile)return new Promise(ok=>entry.file(f=>ok([f])));
  if(entry.isDirectory)return new Promise(ok=>entry.createReader().readEntries(entries=>Promise.all(entries.map(scanEntry)).then(r=>ok(r.flat()))));
  return Promise.resolve([]);
}
function onFileSelect(e){addFiles(Array.from(e.target.files));e.target.value=''}
function pickFiles(){el('fileInput').click()}
function addFiles(arr){
  for(let f of arr)if(!files.some(x=>x.name===f.name&&x.size===f.size&&x.lastModified===f.lastModified))files.push(f);
  renderFiles();
}
function renderFiles(){
  if(!files.length){el('fileList').innerHTML='<div style="text-align:center;color:#4a5f78;padding:20px">还没有添加文件</div>';el('clearBtn').style.display='none';el('convertBtn').style.display='none';return}
  el('fileList').innerHTML=files.map((f,i)=>'<div class="file-item"><span class="ext">'+extOf(f.name)+'</span><span class="name">'+esc(f.name)+'</span><span class="del" onclick="removeFile('+i+')">×</span></div>').join('');
  el('clearBtn').style.display='';el('convertBtn').style.display='';
}
function removeFile(i){files.splice(i,1);renderFiles()}
function clearAll(){files=[];renderFiles();el('results').innerHTML='';el('progressWrap').classList.remove('show')}
async function pickFolder(){
  try{let dir=await showDirectoryPicker();addFiles(await scanDirHandle(dir))}catch(e){if(e.name!=='AbortError')console.error(e)}
}
async function scanDirHandle(h){
  let out=[];
  for await(let[n,e]of h.entries()){
    if(e.kind==='file'){let f=await e.getFile();out.push(new File([f],n,{type:f.type,lastModified:f.lastModified}))}
    else if(e.kind==='directory')out=out.concat(await scanDirHandle(e));
  }
  return out;
}
function extOf(n){let i=n.lastIndexOf('.');return i>=0?n.slice(i+1).toLowerCase():'?'}
function esc(s){return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;')}
async function startConvert(){
  if(!files.length)return;
  el('progressWrap').classList.add('show');el('results').innerHTML='';el('convertBtn').disabled=true;
  let total=files.length,ok=0,fail=0;
  for(let i=0;i<files.length;i++){
    let f=files[i];
    el('progressFill').style.width=(i/total*100)+'%';
    el('progressText').textContent='转换中... '+(i+1)+'/'+total+' — '+f.name;
    try{
      let fd=new FormData();fd.append('file',f);
      let r=await fetch('/api/convert',{method:'POST',body:fd});
      let d=await r.json();
      if(d.error){fail++;el('results').innerHTML+='<div class="result-item err"><span class="icon">❌</span><div class="text">'+esc(f.name)+'<small>'+esc(d.error)+'</small></div></div>'}
      else{ok++;el('results').innerHTML+='<div class="result-item ok"><span class="icon">✅</span><div class="text">'+esc(f.name)+' → '+esc(d.output)+'<small>'+d.size+' 字符</small></div><a class="act" href="/api/open-file?name='+encodeURIComponent(d.output)+'" target="_blank" title="打开文件">📂</a></div>'}
    }catch(e){fail++;el('results').innerHTML+='<div class="result-item err"><span class="icon">❌</span><div class="text">'+esc(f.name)+'<small>网络错误</small></div></div>'}
  }
  el('progressFill').style.width='100%';el('progressText').textContent='完成! 成功 '+ok+' / 失败 '+fail;el('convertBtn').disabled=false;
  if(ok>0)el('results').innerHTML+='<div style="text-align:center;margin-top:16px"><a class="btn btn-primary" href="/api/open-output" target="_blank" style="text-decoration:none">📁 打开输出文件夹</a></div>';
}
</script>
</body>
</html>"""


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self._serve_html()
        elif self.path == "/api/ping":
            self._json({"ok": True, "markitdown": HAS_MD})
        elif self.path == "/api/open-output":
            os.startfile(str(OUTPUT_DIR))
            self._json({"ok": True})
        elif self.path.startswith("/api/open-file"):
            qs = urllib.parse.urlparse(self.path).query
            params = urllib.parse.parse_qs(qs)
            name = params.get("name", [None])[0]
            if name:
                fpath = (OUTPUT_DIR / name).resolve()
                if str(fpath).startswith(str(OUTPUT_DIR.resolve())) and fpath.exists():
                    os.startfile(str(fpath))
                    self._json({"ok": True})
                else:
                    self._json({"error": "文件不存在"})
            else:
                self._json({"error": "缺少文件名"})
        else:
            self.send_error(404)

    def do_POST(self):
        try:
            if self.path == "/api/convert":
                self._handle_convert()
            elif self.path == "/api/set-outdir":
                self._handle_set_outdir()
            else:
                self.send_error(404)
        except Exception as e:
            self._json({"error": f"服务器错误: {e}"})

    def _serve_html(self):
        body = HTML.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        self.end_headers()
        self.wfile.write(body)

    def _handle_convert(self):
        if not HAS_MD:
            self._json({"error": "MarkItDown 未安装。pip install markitdown[all]"})
            return

        ctype = self.headers.get("Content-Type", "")
        clen = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(clen)

        import email.parser

        fake_headers = ("Content-Type: " + ctype + "\r\n\r\n").encode("utf-8") + raw
        msg = email.parser.BytesParser().parsebytes(fake_headers)

        for part in msg.walk():
            disp = part.get_content_disposition()
            if disp != "attachment" and not part.get_filename():
                continue
            filename = part.get_filename()
            if not filename:
                continue

            # 修复中文文件名编码：确保是合法的 Unicode 字符串
            try:
                filename = str(filename)
            except Exception:
                pass  # 已经是 str

            body = part.get_payload(decode=True)
            if not body:
                self._json({"error": "文件内容为空"})
                return

            suffix = Path(filename).suffix or ".tmp"
            tmp_path = None
            try:
                with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tf:
                    tf.write(body)
                    tmp_path = tf.name

                result = MD.convert(tmp_path)
                md_text = result.text_content

                # 安全的输出文件名：保留原文件名但确保合法
                safe_stem = Path(filename).stem
                # 移除 Windows 不允许的字符
                for ch in r'<>:"/\|?*':
                    safe_stem = safe_stem.replace(ch, "_")
                if not safe_stem.strip():
                    safe_stem = "converted"
                out_name = safe_stem + ".md"
                out_path = OUTPUT_DIR / out_name

                # 确保输出目录存在
                OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

                out_path.write_text(md_text, encoding="utf-8")

                os.startfile(str(out_path))

                self._json({"ok": True, "output": out_name, "size": len(md_text)})
            except Exception as e:
                self._json({"error": str(e)})
            finally:
                if tmp_path:
                    try:
                        os.unlink(tmp_path)
                    except OSError:
                        pass
            return
        self._json({"error": "未找到有效的文件数据"})

    def _handle_set_outdir(self):
        length = int(self.headers.get("Content-Length", 0))
        data = json.loads(self.rfile.read(length))
        global OUTPUT_DIR
        d = data.get("dir", "").strip()
        if d:
            new_dir = ROOT / d
            new_dir.mkdir(exist_ok=True)
            OUTPUT_DIR = new_dir
        self._json({"ok": True, "outdir": str(OUTPUT_DIR)})

    def _json(self, data):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main():
    global HAS_MD, MD

    print(f"\n  [ToMarkDown] 文档转 Markdown 可视化工具")
    print(f"  地址: http://localhost:{PORT}")
    print(f"  输出文件夹: {OUTPUT_DIR}")

    if not HAS_MD:
        print(f"  MarkItDown 未安装，正在自动安装...")
        import subprocess as _sp
        try:
            _sp.check_call([sys.executable, "-m", "pip", "install", "markitdown[all]", "-q"])
            from markitdown import MarkItDown as _MD
            MD = _MD()
            HAS_MD = True
            print(f"  MarkItDown: 安装成功!")
        except Exception as _e:
            print(f"  MarkItDown: 安装失败 ({_e})")
            print(f"  请手动运行: pip install markitdown[all]")
    else:
        print(f"  MarkItDown: 已安装")

    print(f"\n  浏览器将自动打开。关闭此窗口即停止服务。")
    print(f"  转换完成后会自动打开文件。\n")

    import socket

    server = http.server.HTTPServer(("127.0.0.1", PORT), Handler)
    server.allow_reuse_address = True

    def open_browser():
        import time

        time.sleep(0.8)
        try:
            webbrowser.open(f"http://localhost:{PORT}")
        except Exception as e:
            print(f"  [警告] 无法自动打开浏览器: {e}")
            print(f"  请手动访问 http://localhost:{PORT}")

    threading.Thread(target=open_browser, daemon=True).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n  已停止。")
        server.shutdown()
    except Exception as e:
        print(f"\n  [错误] 服务启动失败: {e}")
        import time

        time.sleep(3)


if __name__ == "__main__":
    main()
