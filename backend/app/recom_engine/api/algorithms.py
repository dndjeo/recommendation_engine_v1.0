from fastapi import APIRouter
from typing import List

from app.recom_engine.schemas import AlgorithmInfo, AlgorithmListResponse
from app.recom_engine.algorithms import list_algorithms, ALGORITHM_REGISTRY
from app.common.exceptions import NotFoundException

router = APIRouter(prefix="/algorithms", tags=["Algorithms"])


@router.get("", response_model=AlgorithmListResponse)
async def get_algorithms():
    """사용 가능한 알고리즘 목록 조회"""
    algorithms = list_algorithms()

    return AlgorithmListResponse(
        algorithms=[
            AlgorithmInfo(
                name=algo["name"],
                description=algo["description"],
                default_params=algo["default_params"],
                param_schema=algo["param_schema"],
            )
            for algo in algorithms
        ]
    )


@router.get("/{algorithm_name}", response_model=AlgorithmInfo)
async def get_algorithm_detail(algorithm_name: str):
    """알고리즘 상세 정보 조회"""
    if algorithm_name not in ALGORITHM_REGISTRY:
        raise NotFoundException(
            f"Algorithm '{algorithm_name}' not found. "
            f"Available: {list(ALGORITHM_REGISTRY.keys())}"
        )

    algo_cls = ALGORITHM_REGISTRY[algorithm_name]

    return AlgorithmInfo(
        name=algo_cls.name,
        description=algo_cls.description,
        default_params=algo_cls.default_params,
        param_schema=algo_cls.get_param_schema(),
    )
