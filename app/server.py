import os
import threading
import webbrowser

import uvicorn
from starlette.applications import Starlette
from starlette.responses import FileResponse, JSONResponse
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles

from app.demo import Demo, read_results
from config import BETA

STATIC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
PORT = int(os.environ.get("PORT", 8000))
demo = Demo()


def not_ready():
    return JSONResponse({"error": "The model is still loading."}, status_code=503)


def beta_of(request):
    return float(request.query_params.get("beta", BETA))


def index(request):
    return FileResponse(os.path.join(STATIC, "index.html"))


def status(request):
    return JSONResponse(demo.status())


def overview(request):
    return JSONResponse(demo.overview) if demo.ready else not_ready()


def results(request):
    return JSONResponse(read_results())


def shoppers(request):
    if not demo.ready:
        return not_ready()
    return JSONResponse(demo.showcase[request.path_params["target"]])


def shopper(request):
    if not demo.ready:
        return not_ready()
    target, u = request.path_params["target"], request.path_params["u"]
    if u not in demo.cases.get(target, {}):
        return JSONResponse({"error": "Unknown test shopper."}, status_code=404)
    return JSONResponse(demo.shopper(target, u, beta_of(request)))


def search(request):
    return JSONResponse(demo.search(request.query_params.get("q", ""))) if demo.ready else not_ready()


def product(request):
    if not demo.ready:
        return not_ready()
    i = request.path_params["item"]
    if not 0 <= i < demo.d.n_items:
        return JSONResponse({"error": "Unknown product."}, status_code=404)
    return JSONResponse(demo.product_page(i))


async def custom(request):
    if not demo.ready:
        return not_ready()
    body = await request.json()
    picks = body.get("picks", [])
    if not picks:
        return JSONResponse({"error": "Add at least one product."}, status_code=400)
    return JSONResponse(demo.custom(picks, float(body.get("beta", BETA))))


app = Starlette(routes=[
    Route("/", index),
    Route("/api/status", status),
    Route("/api/overview", overview),
    Route("/api/results", results),
    Route("/api/shoppers/{target}", shoppers),
    Route("/api/shopper/{target}/{u:int}", shopper),
    Route("/api/search", search),
    Route("/api/product/{item:int}", product),
    Route("/api/custom", custom, methods=["POST"]),
    Mount("/static", StaticFiles(directory=STATIC)),
])


if __name__ == "__main__":
    demo.start()
    threading.Timer(1.5, webbrowser.open, [f"http://127.0.0.1:{PORT}"]).start()
    uvicorn.run(app, host="127.0.0.1", port=PORT, log_level="warning")
