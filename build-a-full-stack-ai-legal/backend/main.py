import uuid
from pathlib import Path
from fastapi import FastAPI,File,HTTPException,UploadFile
from fastapi.responses import FileResponse,StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel,Field
from .documents import DocumentError,extract
from .local_ai import analysis,chat,stream
app=FastAPI(title='Juris API'); contracts={}
class ChatBody(BaseModel): contract_id:str; question:str=Field(min_length=2,max_length=2000)
@app.get('/api/health')
async def health(): return {'status':'ok','mode':'local privacy'}
@app.post('/api/contracts')
async def upload(file:UploadFile=File(...)):
    try: filename,text=extract(file.filename,await file.read())
    except DocumentError as exc: raise HTTPException(422,str(exc)) from exc
    finally: await file.close()
    ident=str(uuid.uuid4());contracts[ident]={'filename':filename,'text':text};return {'contract_id':ident,'filename':filename,'characters':len(text)}
@app.post('/api/contracts/{ident}/analysis')
async def analyze(ident:str):
    if ident not in contracts: raise HTTPException(404,'Contract session not found. Upload again.')
    return StreamingResponse(stream(analysis(contracts[ident]['text'])),media_type='text/plain; charset=utf-8')
@app.post('/api/chat')
async def ask(body:ChatBody):
    if body.contract_id not in contracts: raise HTTPException(404,'Contract session not found. Upload again.')
    return StreamingResponse(stream(chat(contracts[body.contract_id]['text'],body.question)),media_type='text/plain; charset=utf-8')
DIST=Path(__file__).resolve().parent.parent/'frontend'/'dist'
if DIST.exists():
    app.mount('/assets',StaticFiles(directory=DIST/'assets'),name='assets')
    @app.get('/{path:path}',include_in_schema=False)
    async def frontend(path:str):
        target=DIST/path;return FileResponse(target if path and target.is_file() else DIST/'index.html')
