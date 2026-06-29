from fastapi import FastAPI
from langserve import add_routes

from langchain_flows.auth import langserve_auth_config
from langchain_flows.chains import rag_retrieval_chain, tutor_chain
from langchain_flows.schemas import (
    LangRagSearchInput,
    LangRagSearchOutput,
    LangTutorInput,
    LangTutorOutput,
)


def register_langserve_routes(app: FastAPI) -> None:
    """Mount LangServe endpoints for tutor and RAG runnables."""
    add_routes(
        app,
        tutor_chain,
        path="/langserve/tutor",
        input_type=LangTutorInput,
        output_type=LangTutorOutput,
        per_req_config_modifier=langserve_auth_config,
        playground_type="default",
    )
    add_routes(
        app,
        rag_retrieval_chain,
        path="/langserve/rag",
        input_type=LangRagSearchInput,
        output_type=LangRagSearchOutput,
        per_req_config_modifier=langserve_auth_config,
        playground_type="default",
    )

