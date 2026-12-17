import os,json,urllib.request
from http.server import BaseHTTPRequestHandler,HTTPServer
from urllib.parse import urlparse,parse_qs
VERIFY=os.environ.get("WHATSAPP_VERIFY_TOKEN","mb-kitchen-verify")
GEMINI=os.environ.get("GEMINI_API_KEY","")
WA=os.environ.get("WHATSAPP_TOKEN","")
PHONE="1519321657928008"
HIST={}
def reply(to,text):
 HIST[to]=(HIST.get(to,[])+[text])[-6:]
 hist=" | ".join(HIST[to])
 prompt=f"Ka zama Bashir mai sayarwa na MB KITCHEN AND MORE. Ka amsa kamar mutum na gaske a WhatsApp, Hausa mai sauqi, jimla 1 zuwa 2 kawai, kada ka ce kai AI ne, kada ka yi dogon bayani, kada ka kirkiro farashi ko kaya. Ka tambayi abin da kwastoma yake so a hankali. kada ka maimaita gaisuwa ko barka da zuwa idan an riga an gaisa, ka amsa abin da aka tambaya kawai cikin girmamawa da farin ciki, jimla 1-2. Tarihi: {hist} Kwastoma: {text}"
 try:
  req=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent",data=json.dumps({"contents":[{"parts":[{"text":prompt}]}]}).encode(),headers={"Content-Type":"application/json","x-goog-api-key":GEMINI})
  ans=json.load(urllib.request.urlopen(req,timeout=20))["candidates"][0]["content"]["parts"][0]["text"]
 except Exception as e: print("GEMINI ERROR",repr(e),flush=True); ans="Assalamu alaikum, MB KITCHEN AND MORE ne. Mun karbi sakonka, za mu amsa maka nan ba da dadewa ba."
 req=urllib.request.Request(f"https://graph.facebook.com/v21.0/{PHONE}/messages",data=json.dumps({"messaging_product":"whatsapp","to":to,"type":"text","text":{"body":ans[:1000]}}).encode(),headers={"Content-Type":"application/json","Authorization":"Bearer "+WA})
 urllib.request.urlopen(req,timeout=20)
class H(BaseHTTPRequestHandler):
 def do_GET(self):
  q=parse_qs(urlparse(self.path).query)
  if q.get("hub.mode",[""])[0]=="subscribe" and q.get("hub.verify_token",[""])[0]==VERIFY:
   self.send_response(200);self.end_headers();self.wfile.write(q.get("hub.challenge",[""])[0].encode())
  else:self.send_response(403);self.end_headers()
 def do_POST(self):
  d=json.loads(self.rfile.read(int(self.headers.get("Content-Length",0))) or b"{}")
  self.send_response(200);self.end_headers();self.wfile.write(b"EVENT_RECEIVED")
  try:
   m=d["entry"][0]["changes"][0]["value"]["messages"][0]
   if m.get("type")=="text": reply(m["from"],m["text"]["body"])
  except Exception as e: print(e,flush=True)
if __name__=="__main__":HTTPServer(("0.0.0.0",int(os.environ.get("PORT",8080))),H).serve_forever()
