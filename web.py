from fastapi.staticfiles import StaticFiles

from api.main import app


# Replace existing root endpoint with React frontend
app.router.routes[:] = [
    route
    for route in app.router.routes
    if getattr(route, "path", None) != "/"
]

app.mount(
    "/",
    StaticFiles(
        directory="/app/static",
        html=True
    ),
    name="frontend"
)
