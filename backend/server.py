from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs, quote
from urllib.request import urlopen, Request
from pathlib import Path
import json

DATA = Path("/data/visits.txt")
DATA.parent.mkdir(parents=True, exist_ok=True)

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed_url = urlparse(self.path)
        if parsed_url.path not in ("/api", "/api/"):
            self.send_error(404)
            return
        
        query = parse_qs(parsed_url.query)
        prompt = query.get('prompt', ['Расскажи короткую шутку про Docker'])[0]
        
        count = int(DATA.read_text() or "0") if DATA.exists() else 0
        count += 1
        DATA.write_text(str(count))
        
        try:
            encoded_prompt = quote(prompt)
            ai_url = f"https://text.pollinations.ai/{encoded_prompt}"
            
            req = Request(ai_url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'})
            
            with urlopen(req, timeout=30) as response:
                ai_text = response.read().decode('utf-8')
        except Exception as e:
            ai_text = f"Ошибка при обращении к ИИ: {str(e)}"
            
        body = json.dumps({
            "message": "Docker и ИИ работают!",
            "prompt": prompt,
            "ai_response": ai_text,
            "visits": count
        }, ensure_ascii=False).encode("utf-8")
        
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

HTTPServer(("0.0.0.0", 8000), Handler).serve_forever()