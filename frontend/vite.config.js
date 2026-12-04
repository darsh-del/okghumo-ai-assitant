// Dev: /api is proxied to the local FastAPI (uvicorn app.main:app). Prod: FastAPI serves frontend/dist on the same origin.
export default { server: { proxy: { '/api': 'http://localhost:8000' } } }
