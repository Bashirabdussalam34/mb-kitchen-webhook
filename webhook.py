import os, json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
VERIFY=os.environ.get("WHATSAPP_VERIFY_TOKEN","mb-kitchen-verify")
class H(BaseHTTPRequestHandler):
 def do_GET(self):
  q=parse_qs(urlparse(self.path).query)
  if q.get("hub.mode",[""])[0]=="subscribe" and q.get("hub.verify_token",[""])[0]==VERIFY:
   self.send_response(200); self.end_headers(); self.wfile.write(q.get("hub.challenge",[""])[0].encode())
  else: self.send_response(403); self.end_headers()
 def do_POST(self):
  data=self.rfile.read(int(self.headers.get("Content-Length",0)))
  print(data.decode()[:2000], flush=True)
  self.send_response(200); self.end_headers(); self.wfile.write(b"EVENT_RECEIVED")
if __name__=="__main__": HTTPServer(("0.0.0.0",int(os.environ.get("PORT",8080))),H).serve_forever()
