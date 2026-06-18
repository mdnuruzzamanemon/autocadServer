import utils.session
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from urllib.parse import urlparse
import os

# Listen on all interfaces (required for CapRover/Docker)
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", 8000))

DrawingList =[
'DRAWING TITLE',
'LIST OF STRUCTURAL DRAWINGS',
'GENERAL NOTE-1',
'GENERAL NOTE-2',
'PILE LAYOUT PLAN',
'DETAIL OF PILE',
# 'FOOTING LAYOUT PLAN',
# 'DETAILS FOOTING',
'PILE CAP LAYOUT PLAN',
'DETAILS OF PILE CAP',
'COLUMN LAYOUT PLAN',
'REINFORCEMENT DETAILS OF COLUMN',
# 'REINFORCEMENT DETAILS OF SHEAR WALL, SW15W2',
# 'REINFORCEMENT DETAILS OF SHEAR WALL, SW3',
'REINFORCEMENT DETAILS OF LIFT CORE',
'DETAILS OF UNDER GROUND WATER RESERVOIR',
'GRADE BEAM FRAMING PLAN',
'REINFORCEMENT DETAILS OF GRADE BEAM, GB',
'REINFORCEMENT DETAILS OF GRADE BEAM, GB',
'TYPICAL BEAM FRAMING PLAN',
'REINFORCEMENT DETAILS OF TYPICAL FLOOR FB',
'REINFORCEMENT DETAILS OF TYPICAL FLOOR FB',
'REINFORCEMENT DETAILS OF TYPICAL FLOOR',
'REINFORCEMENT DETAILS OF STAIR-1',
'DETAILS OF MACHINE ROOM BOTTOM SLAB & DETAILS OF BEAM',
'REINFORCEMENT DETAILS OF O.H.W.T.',
'REINFORCEMENT DETAILS TOP SLAB',
'REINFORCEMENT DETAILS OF SLAB ON GRADE',
'REINFORCEMENT DETAILS OF LINTEL, PARAPET, DROPWALL',
# 'BRACING LAYOUT PLAN',
# 'BOUNDARY WALL DETAILS',
]
max_item = max(DrawingList, key=len)
mLetter=len(max_item)
x0,y0=-0,0
txht=200
vl1,vl2,vl3,vl4=0,txht*5,txht*5,mLetter*txht*.65  #Spacing
tables, texts= [], []
tables.append(f'PL {x0+vl1},{y0} {x0+vl1+vl2+vl3+vl4},{y0} ') # y0 line
for i, text in enumerate(DrawingList,start=1):
    # print(i-2,f'-{text}')
    y=y0-i*2*txht
    # texts.append(f'-text l {1000},{y} 60 0 {text}')
    if i==1:
        texts.append(f'-text c {x0+vl2/2},{y+txht/2} {txht} 0 SL No') # SlNo
        texts.append(f'-text c {x0+vl2+vl3/2},{y+txht/2} {txht} 0 S-SLNo')  # s-SlNo
        texts.append(f'-text c {x0+vl2+vl3+vl4/4},{y+txht/2} {txht} 0 {text}')
    else:
        texts.append(f'-text c {x0+vl2/2},{y+txht/2} {txht} 0 {i-1}')  # SlNo
        texts.append(f'-text c {x0+vl2+vl3/2},{y+txht/2} {txht} 0 S-{i-2}')  # s-SlNo
        texts.append(f'-text l {x0+vl2+vl3+txht},{y+txht/2} {txht} 0 {text}')
    tables.append(f'PL {x0+vl1},{y} {x0+vl1+vl2+vl3+vl4},{y} ')
# Vertical lines
tables.append(f'rec f 0 {x0-txht/2},{y0+txht/2} {x0+vl1+vl2+vl3+vl4+txht/2},{y-txht/2}') # rec border
for offset in (vl1, vl1+vl2, vl1+vl2+vl3, vl1+vl2+vl3+vl4):
    tables.append(f'PL {x0+offset},{y0} {x0+offset},{y} ')

def analyze_input():
    lists = (
            ['CLAYER Table'] + tables +
            ['CLAYER Text'] + texts +
            ['CLAYER 0 ', '-DIMSTYLE R Grid dim\n']
    )
    return lists
# ListValues=analyze_input()
# print(ListValues)
# for x in ListValues:
#     print(x)

class AnalysisRequestHandler(BaseHTTPRequestHandler):
    def _send_json(self, status_code, data):
        response = json.dumps(data, indent=2).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()
        self.wfile.write(response)
    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/health":
            self._send_json(200, {"status": "ok", "message": "Server is running"})
            return
        self._send_json(404, {"status": "error", "message": "Route not found"})
    def do_POST(self):
        path = urlparse(self.path).path
        if path != "/analyze":
            self._send_json(404, {"status": "error", "message": "Route not found"})
            return
        content_length = int(self.headers.get("Content-Length", 0))
        raw_body = self.rfile.read(content_length)
        try:
            payload = json.loads(raw_body.decode("utf-8"))
        except json.JSONDecodeError:
            self._send_json(400, {"status": "error", "message": "Invalid JSON"})
            return
        # result = analyze_input()
        self._send_json(200, analyze_input())
    def log_message(self, format, *args):
        print("%s - %s" % (self.address_string(), format % args))
def main():
    server = ThreadingHTTPServer((HOST, PORT), AnalysisRequestHandler)
    print(f"Analysis server running at http://{HOST}:{PORT}")
    print("Desktop app should send POST requests to /analyze")
    server.serve_forever()
if __name__ == "__main__":
    main()
