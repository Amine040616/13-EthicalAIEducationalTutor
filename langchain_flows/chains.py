from typing import Any

from langchain_core.runnables import RunnableConfig, RunnableLambda

from config.settings import settings
from langchain_flows.auth import current_user_from_config
from langchain_flows.schemas import (
    LangRagSearchInput,
    LangRagSearchOutput,
    LangTutorInput,
    LangTutorOutput,
)
from rag.rag_service import rag_service
from services.tutor_service import tutor_service


def _coerce_tutor_input(payload: LangTutorInput | dict[str, Any]) -> LangTutorInput:
    if isinstance(payload, LangTutorInput):
        return payload
    return LangTutorInput(**payload)


def _coerce_rag_input(payload: LangRagSearchInput | dict[str, Any]) -> LangRagSearchInput:
    if isinstance(payload, LangRagSearchInput):
        return payload
    return LangRagSearchInput(**payload)


def run_tutor_chain(
    payload: LangTutorInput | dict[str, Any],
    config: RunnableConfig | None = None,
) -> dict[str, Any]:
    """Run the existing tutor workflow behind a LangChain Runnable."""
    tutor_input = _coerce_tutor_input(payload)
    current_user = current_user_from_config(config)
    result = tutor_service.generate_answer(
        session_id=f"{current_user['id']}:{tutor_input.session_id}",
        user_message=tutor_input.message,
        safety_enabled=settings.ENABLE_SAFEGUARD,
        user_role=current_user["role"],
        safety_level=tutor_input.safety_level,
        user_id=current_user["id"],
        use_rag=tutor_input.use_rag,
        rag_top_k=tutor_input.rag_top_k,
    )
    return LangTutorOutput(
        session_id=tutor_input.session_id,
        response=result["response"],
        safe=result["safe"],
        reason=result["reason"],
        risk_score=result["risk_score"],
        risk_level=result["risk_level"],
        safety_level=result["safety_level"],
        citations=result.get("citations", []),
    ).model_dump()


def run_rag_retrieval_chain(
    payload: LangRagSearchInput | dict[str, Any],
    config: RunnableConfig | None = None,
) -> dict[str, Any]:
    """Run user-scoped RAG retrieval behind a LangChain Runnable."""
    rag_input = _coerce_rag_input(payload)
    current_user = current_user_from_config(config)
    results = rag_service.retrieve(
        user_id=current_user["id"],
        query=rag_input.query,
        top_k=rag_input.top_k,
    )
    return LangRagSearchOutput(
        query=rag_input.query,
        results=results,
    ).model_dump()


tutor_chain = RunnableLambda(run_tutor_chain).with_types(
    input_type=LangTutorInput,
    output_type=LangTutorOutput,
)

rag_retrieval_chain = RunnableLambda(run_rag_retrieval_chain).with_types(
    input_type=LangRagSearchInput,
    output_type=LangRagSearchOutput,
)
