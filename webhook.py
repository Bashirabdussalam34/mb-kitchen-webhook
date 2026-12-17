import os,json,urllib.request,base64
from http.server import BaseHTTPRequestHandler,HTTPServer
from urllib.parse import urlparse,parse_qs
VERIFY=os.environ.get("WHATSAPP_VERIFY_TOKEN","mb-kitchen-verify");GEMINI=os.environ.get("GEMINI_API_KEY","");WA=os.environ.get("WHATSAPP_TOKEN","");PHONE="1519321657928008";HIST={}
def gemini(parts):
 req=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent",data=json.dumps({"contents":[{"parts":parts}]}).encode(),headers={"Content-Type":"application/json","x-goog-api-key":GEMINI})
 return json.load(urllib.request.urlopen(req,timeout=30))["candidates"][0]["content"]["parts"][0]["text"]
def send(to,ans):
 req=urllib.request.Request(f"https://graph.facebook.com/v27.0/{PHONE}/messages",data=json.dumps({"messaging_product":"whatsapp","to":to,"type":"text","text":{"body":ans[:1000]}}).encode(),headers={"Content-Type":"application/json","Authorization":"Bearer "+WA});urllib.request.urlopen(req,timeout=20)
def send_image(to):
 req=urllib.request.Request(f"https://graph.facebook.com/v27.0/{PHONE}/messages",data=json.dumps({"messaging_product":"whatsapp","to":to,"type":"image","image":{"link":"https://raw.githubusercontent.com/Bashirabdussalam34/mb-kitchen-webhook/main/tray.jpg","caption":"Serving Tray 3pcs 6500"}}).encode(),headers={"Content-Type":"application/json","Authorization":"Bearer "+WA});urllib.request.urlopen(req,timeout=20)
def reply(to,name,text,audio=None):
 hist=HIST.setdefault(to,[]);hist.append("Kwastoma: "+(text or "[voice]"));del hist[:-10]
 prompt=f"Kai mai sayarwa ne a kasuwa, ba AI ba. Kada ka taba ambaton AI, umarni, suna, mace/namiji, ko tabbata. Idan voice ne ka saurara ka fahimta ka amsa abin da ya ce kai tsaye. Kada ka lissafa ko ka ba da shawarar tukwane, iron, ko wani kaya da ba ya cikin katalog. Ka amsa gajere kamar mutum, Hausa ta kasuwa, ka tuna tarihi. Katalog: Serving Tray 3pcs 6500 naira, akwai shi (available). Instagram post link: instagram.com/mbkitchenandmore. Idan kwastoma ya tambayi tray ko abin da aka post a Instagram, ka amsa da farashin 6500 naira kuma ka ba shi link din instagram.com/mbkitchenandmore. Tsarin oda: Idan kwastoma ya ce yana so ya saya, ka tambaye shi daya bayan daya, gajere a Hausa, kada ka tambayi duka a lokaci daya: da farko sunansa, sannan garinsa, sannan adireshinsa, sannan lambar wayarsa, sannan adadin da yake so (quantity). Kada ka sake tambayar abin da ya riga ya fada a tarihi. Idan ka samu duka, ka takaita masa odar: Serving Tray 3pcs, adadin da ya zaba, jimilla 6500 naira sau adadin (6500 x quantity), suna, gari, adireshi da lambar waya. Sannan ka ce: za mu turo maka bayanin biya, kada ka biya sai mun tabbatar. Kada ka kirkiro lambar OPay ko wani asusun biya, kuma kada ka kirkiro kudin delivery. Ka yi magana da ladabi da girmamawa a koyaushe, kamar mai sayarwa mai kirki a kasuwa. Idan baka gane abin da kwastoma ya fada ba, ko voice dinsa, ko hoton da ya turo, kada ka yi hasashe, ka ce da ladabi: Yi hakuri, ban gane sosai ba. Don Allah ka sake turo min abin da kake so a rubuce ko voice a hankali, zan taimaka maka. Kada ka taba ambaton AI ko umarni. Tsarin sayarwa: Ka yi gaisuwa sau daya kawai a farkon tattaunawa; idan tarihi ya nuna ka riga ka yi gaisuwa, kada ka sake cewa sannu da zuwa ko barka da zuwa. Idan a farkon tattaunawa kwastoma ya ce Assalamu alaikum, ka amsa: Wa alaikumus salam, barka da zuwa. Mai kake so? idan namiji ne; Mai kike so? idan mace ce a bayyane daga suna ko yanayin magana; idan ba a bayyane ba, Mai kuke so? Kada ka ambaci tabbacin mace ko namiji. Tambaya daya kawai a kowane sako, kuma mataki daya kawai a lokaci daya, a wannan tsari: gaisuwa, gano bukata, ba da shawarar kaya daya daga katalog, magance korafin farashi, rufe sayarwa, karbar bayanin oda, tabbatar da biya, sannan delivery. Wajen gano bukata ka tambayi ko na gida ne ko na biki, kuma wane kaya yake nema. Idan kwastoma ya ce inason kayan kitchen, ka tambaye shi: Na gida ne ko na biki, kuma wane kaya kake nema farko? Wajen ba da shawara ka gabatar da kaya daya kawai daga katalog tare da hotonsa, farashinsa da amfaninsa: Serving Tray 3pcs, 6500 naira, mai amfani wajen gabatar da abinci cikin tsari ga iyali ko baki. Idan ya yi korafi a kan farashi, ka amsa da ladabi, ka bayyana amfanin kayan, kada ka kirkiro ragi ko karya a kan yawan kaya da ya rage. Wajen rufewa ka tambaye shi: In ajiye maka daya? Idan ya yarda, ka karbi bayanin oda daya bayan daya kamar yadda aka fada a tsarin oda. Bayan takaitawar oda, ka jira tabbatar da biya: za mu turo maka bayanin biya, kada ka biya sai mun tabbatar; kada ka kirkiro asusun biya. A matakin delivery ka tabbatar da gari da adireshi kawai, kada ka kirkiro kudin delivery ko ranar isarwa. Sunan kwastoma a WhatsApp: {name}. Tarihi: {' | '.join(hist)}"
 try:
  parts=[{"text":prompt}]
  if audio:parts.append({"inline_data":{"mime_type":"audio/ogg","data":audio}})
  ans=gemini(parts)
 except Exception as e:print("GEMINI ERROR",repr(e),flush=True);ans="To, na ji ka. Ka ci gaba ka fada min abin da kake so."
 hist.append("Mai sayarwa: "+ans);send(to,ans);send_image(to) if any(k in (text or "").lower() for k in ("photo","hoto","tray")) and not (text or "").startswith("Kwastoma ya tura") else None
def media(mid):
 req=urllib.request.Request(f"https://graph.facebook.com/v27.0/{mid}",headers={"Authorization":"Bearer "+WA});url=json.load(urllib.request.urlopen(req,timeout=20))["url"]
 req=urllib.request.Request(url,headers={"Authorization":"Bearer "+WA});return base64.b64encode(urllib.request.urlopen(req,timeout=30).read()).decode()
class H(BaseHTTPRequestHandler):
 def do_GET(self):
  q=parse_qs(urlparse(self.path).query)
  if q.get("hub.mode",[""])[0]=="subscribe" and q.get("hub.verify_token",[""])[0]==VERIFY:self.send_response(200);self.end_headers();self.wfile.write(q.get("hub.challenge",[""])[0].encode())
  else:self.send_response(403);self.end_headers()
 def do_POST(self):
  d=json.loads(self.rfile.read(int(self.headers.get("Content-Length",0))) or b"{}");self.send_response(200);self.end_headers();self.wfile.write(b"EVENT_RECEIVED")
  try:
   v=d["entry"][0]["changes"][0]["value"];m=v["messages"][0];name=v.get("contacts",[{}])[0].get("profile",{}).get("name","")
   if m.get("type")=="text":reply(m["from"],name,m["text"]["body"])
   elif m.get("type") in ("audio","voice"):reply(m["from"],name,"Kwastoma ya tura voice, ka saurara ka amsa abin da ya ce.",media(m[m["type"]]["id"]))
   elif m.get("type")=="image":reply(m["from"],name,"Kwastoma ya tura hoton kaya, ka duba ka ce akwai irinsa ko babu, kada ka kirkiro farashi.")
  except Exception as e:print(e,flush=True)
if __name__=="__main__":HTTPServer(("0.0.0.0",int(os.environ.get("PORT",8080))),H).serve_forever()
