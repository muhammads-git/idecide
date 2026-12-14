from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from app.auths.authentication import auths_router
from app.routers.decision import d_router

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI()
## connect the routers
app.include_router(auths_router)
app.include_router(d_router)


app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")


@app.get("/", response_class=HTMLResponse)
def dashboard(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={"decisions": []},
    )


@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse(request=request, name="login.html")


@app.get("/register", response_class=HTMLResponse)
def register_page(request: Request):
    return templates.TemplateResponse(request=request, name="register.html")


@app.get("/home")
def home():
    return {"message": "Hello"}


########### MIDDLEWARE ########

@app.middleware('http')
async def auth_cookies(request:Request, call_next):

    print('before endpoint.....')


    response = await call_next(request)

    print('after endpoint......')

    access_token = getattr(request.state, "new_access_token", None)
    refresh_token = getattr(request.state,"new_refresh_token", None)
    
    print('Access token',access_token)
    print('Refresh_token',refresh_token)

    if access_token and refresh_token:
        response.set_cookie(
            key="access_token",
            value=access_token,
            httponly=True,
            samesite="lax",
            path="/",
            max_age=30 * 60
        )

        response.set_cookie(
            key="refresh_token",
            value=refresh_token,
            httponly=True,
            samesite="lax",
            path="/",
            max_age=7 * 24 * 60 * 60
        )

    return response





