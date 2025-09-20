import uvicorn\nfrom app.main import app\n\nif __name__ == '__main__':\n\tuvicorn.run(app, host='127.0.0.1', port=8000)\n
