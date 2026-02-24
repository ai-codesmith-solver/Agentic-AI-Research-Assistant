from src.routes.routes import router
from fastapi import FastAPI


app = FastAPI(title="Agentic AI Research Assistant API", description="An API for an agentic AI research assistant built with LangChain and Pinecone.")
app.include_router(router)

if __name__ == "__main__":
    pass