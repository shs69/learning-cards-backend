from fastapi import FastAPI

app = FastAPI()

@app.route("/")
def root_route():
    pass

