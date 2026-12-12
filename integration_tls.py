# Created and owned by Shoukhin.
"""Isolated TLS range transfer test. Requires operator-installed OpenSSL."""
import tempfile,subprocess,ssl,hashlib,threading,re
from pathlib import Path
from http.server import HTTPServer,BaseHTTPRequestHandler
from core import download
def main():
    data=b"synthetic TLS range data "*1000
    with tempfile.TemporaryDirectory(prefix="oss-tls-test-") as td:
        root=Path(td);cert=root/"cert.pem";key=root/"key.pem"
        subprocess.run(["openssl","req","-x509","-newkey","rsa:2048","-nodes","-days","1","-subj","/CN=localhost","-addext","subjectAltName=IP:127.0.0.1","-keyout",str(key),"-out",str(cert)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=True,timeout=30)
        class Handler(BaseHTTPRequestHandler):
            def log_message(self,*a):pass
            def do_GET(self):
                m=re.fullmatch(r"bytes=(\d+)-(\d+)",self.headers.get("Range",""))
                if self.path!="/sample.bin" or not m:self.send_error(400);return
                a,b=map(int,m.groups())
                if not 0<=a<=b<len(data):self.send_error(416);return
                payload=data[a:b+1]
                self.send_response(206);self.send_header("Content-Range",f"bytes {a}-{b}/{len(data)}");self.send_header("Content-Length",str(len(payload)));self.end_headers();self.wfile.write(payload)
        srv=HTTPServer(("127.0.0.1",0),Handler);ctx=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);ctx.load_cert_chain(str(cert),str(key));srv.socket=ctx.wrap_socket(srv.socket,server_side=True)
        t=threading.Thread(target=srv.serve_forever,daemon=True);t.start()
        try:
            d={"url":"https://127.0.0.1:"+str(srv.server_port)+"/sample.bin","expected_bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),"workers":4}
            dest=root/"result.bin";r=download(d,dest,str(cert));assert r["verified"] and dest.read_bytes()==data
            bad=root/"bad.bin"
            try:download(dict(d,sha256="0"*64),bad,str(cert));raise AssertionError("digest check not enforced")
            except ValueError:assert not bad.exists()
            untrusted=root/"untrusted.bin"
            try:download(d,untrusted);raise AssertionError("TLS trust check not enforced")
            except ssl.SSLCertVerificationError:assert not untrusted.exists()
            print("PASS: four HTTPS ranges, exact digest, wrong digest rejected, untrusted certificate rejected")
        finally:srv.shutdown();srv.server_close();t.join(5)
if __name__=="__main__":main()
