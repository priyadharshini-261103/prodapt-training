
from fastapi import FastAPI,Response
from fastapi.responses import HTMLResponse
app = FastAPI()

@app.get("/")
def meth1():
    return "Hello from meth1"

@app.get("/d1")
def meth():
    return {"msg":"hello"}

@app.get("/lst")
def meth():
    return [1,2,3]

@app.get("/txt")
def meth():
    h1="<h1> Hii HTML </h1>"
    return Response(content=h1,media_type="text/html")
@app.get("/hello",response_class=HTMLResponse)
def meth():
    html_content="""<h1> Hello from /hello </h1>
    <p> welcome </p>
    """
    return html_content