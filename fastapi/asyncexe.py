from fastapi import FastAPI
import asyncio

app=FastAPI()

@app.get("/normal")
def normal():
    import time
    time.sleep(3)
    return{"msg":"this is normal (blocking) request"}

@app.get("/sample")
async def sample():
    await asyncio.sleep(3)
    return{"msg":"this is a sample (non-blocking) request"}