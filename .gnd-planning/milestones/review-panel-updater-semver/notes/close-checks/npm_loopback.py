import base64, io, json, os, pathlib, subprocess, tarfile, tempfile, threading
from http.server import BaseHTTPRequestHandler, HTTPServer
class Local(BaseHTTPRequestHandler):
    def do_PUT(self):
        self.server.doc=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.send_response(201); self.end_headers(); self.wfile.write(b'{"ok":true}')
    def do_GET(self):
        if not hasattr(self.server,"doc"):
            self.send_error(404);return
        doc=self.server.doc
        if self.path.endswith(".tgz"):
            data=base64.b64decode(next(iter(doc["_attachments"].values()))["data"])
        else:
            data=json.dumps(doc).encode()
        self.send_response(200);self.send_header("Content-Length",str(len(data)));self.end_headers();self.wfile.write(data)
    def log_message(self,*args): pass
with tempfile.TemporaryDirectory() as tmp,HTTPServer(("127.0.0.1",0),Local) as srv:
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    p=pathlib.Path(tmp); registry=f"http://127.0.0.1:{srv.server_port}/"
    (p/"package.json").write_text(json.dumps({"name":"sv-probe","version":"1.2.3-rc.1+build.5"}))
    (p/"npmrc").write_text(f"//127.0.0.1:{srv.server_port}/:_authToken=local-fixture-only\n")
    env=dict(PATH=os.environ["PATH"],HOME=tmp,npm_config_registry=registry,npm_config_userconfig=str(p/"npmrc"),npm_config_cache=str(p/"cache"),npm_config_prefix=str(p/"prefix"),npm_config_update_notifier="false",npm_config_audit="false",npm_config_ignore_scripts="true")
    def run(*args):
        r=subprocess.run(["npm",*args],cwd=p,env=env,capture_output=True,text=True)
        if r.returncode: raise RuntimeError(r.stderr)
        return r.stdout.strip()
    print("publish",run("publish","--tag","next","--registry",registry))
    print("latest",run("view","sv-probe@next","version","--json"))
    tgz=base64.b64decode(next(iter(srv.doc["_attachments"].values()))["data"])
    print("tarball",json.load(tarfile.open(fileobj=io.BytesIO(tgz)).extractfile("package/package.json"))["version"])
    print("install",run("install","-g","sv-probe@next","--registry",registry))
    print("installed",json.loads(run("ls","-g","--depth=0","--json"))["dependencies"]["sv-probe"]["version"])
