"""Teste local com frames sintéticos, sem autenticação de produção."""
import asyncio,sys
from websockets.asyncio.server import serve
from websockets.asyncio.client import connect
HOST="127.0.0.1"
PORT=8765
async def handler(ws):
    count=0
    async for frame in ws:
        if not isinstance(frame,bytes) or len(frame)!=320 or count>=100:
            await ws.close(code=1008,reason="frame inválido");return
        count+=1
        await ws.send(str(count))
async def server():
    async with serve(handler,HOST,PORT,max_size=1024):
        await asyncio.Future()
async def client():
    async with connect(f"ws://{HOST}:{PORT}",open_timeout=5) as ws:
        for i in range(1,4):
            await ws.send(bytes(320))
            assert await asyncio.wait_for(ws.recv(),5)==str(i)
        print("3 frames confirmados")
if __name__=="__main__":
    if sys.argv[1:] == ["server"]: asyncio.run(server())
    elif sys.argv[1:] == ["client"]: asyncio.run(client())
    else: raise SystemExit("Uso: stream.py server|client")
