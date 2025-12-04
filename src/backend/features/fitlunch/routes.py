from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import List, Optional

from fastapi import APIRouter, HTTPException, Query

from .schemas import Exercise, History, HistoryCreate, Routine

router = APIRouter(prefix="/api/fitlunch", tags=["fitlunch"])


# 데모용 인메모리 저장소
_ROUTINES: List[Routine] = [
    Routine(
        id="r10",
        name="10분 데스크 스트레칭",
        description="사무실에서 장비 없이 할 수 있는 전신 스트레칭",
        duration=10,
        tags=["사무실", "초급"],
        exercises=[
            Exercise(name="목 스트레칭", duration=60, description="좌우/앞뒤 20초씩, 어깨 긴장 완화"),
            Exercise(name="어깨 롤링", duration=60, description="어깨 관절 풀기"),
            Exercise(name="스탠딩 런지", duration=120, description="양쪽 각 1분, 하체 활성화"),
            Exercise(name="스쿼트", duration=120, description="자세 유지, 무릎 발끝 일직선"),
            Exercise(name="플랭크", duration=60, description="코어 안정화"),
            Exercise(name="호흡 정리", duration=60, description="복식호흡으로 마무리"),
        ],
    ),
    Routine(
        id="r15",
        name="15분 리프레시 서킷",
        description="짧은 유산소 + 근력 혼합 루틴",
        duration=15,
        tags=["맨몸", "중급"],
        exercises=[
            Exercise(name="점핑잭", duration=90, description="워밍업"),
            Exercise(name="푸시업", duration=90, description="무릎대고 가능"),
            Exercise(name="스플릿 런지", duration=180, description="좌우 각 1분 30초"),
            Exercise(name="플랭크 숄더 탭", duration=120, description="코어 + 어깨 안정화"),
            Exercise(name="버피 변형", duration=120, description="점프 없이도 OK"),
            Exercise(name="쿨다운 스트레칭", duration=120, description="햄스트링/어깨"),
        ],
    ),
    Routine(
        id="r20",
        name="20분 파워 포커스",
        description="전신 근지구력 + 힙 중심 루틴",
        duration=20,
        tags=["챌린지", "전신"],
        exercises=[
            Exercise(name="하이니", duration=120, description="무릎 높이 올리기"),
            Exercise(name="푸시업 투 T", duration=150, description="푸시업 후 사이드 T 회전"),
            Exercise(name="글루트 브리지", duration=180, description="엉덩이 수축 유지"),
            Exercise(name="마운틴 클라이머", duration=150, description="리듬 유지"),
            Exercise(name="사이드 플랭크", duration=180, description="좌우 각 90초"),
            Exercise(name="쿨다운", duration=180, description="전신 스트레칭"),
        ],
    ),
]

_HISTORIES: List[History] = []


def _filter_routines(duration: Optional[int]) -> List[Routine]:
    if duration is None:
        return _ROUTINES
    return [r for r in _ROUTINES if r.duration == duration]


@router.get("/routines", response_model=List[Routine])
def list_routines(duration: Optional[int] = Query(default=None, description="요청 시간(분)")):
    return _filter_routines(duration)


@router.get("/routines/{routine_id}", response_model=Routine)
def get_routine(routine_id: str):
    for r in _ROUTINES:
        if r.id == routine_id:
            return r
    raise HTTPException(status_code=404, detail="루틴을 찾을 수 없습니다")


@router.post("/histories", response_model=History)
def add_history(payload: HistoryCreate):
    routine = next((r for r in _ROUTINES if r.id == payload.routine_id), None)
    if routine is None:
        raise HTTPException(status_code=404, detail="루틴을 찾을 수 없습니다")
    now = datetime.now(timezone.utc)
    history = History(
        id=str(uuid.uuid4()),
        user_id="demo-user",
        routine_id=payload.routine_id,
        start_time=payload.start_time,
        end_time=payload.end_time,
        calories_burned=payload.calories_burned,
        created_at=now,
    )
    _HISTORIES.append(history)
    return history


@router.get("/histories", response_model=List[History])
def list_histories():
    return _HISTORIES
