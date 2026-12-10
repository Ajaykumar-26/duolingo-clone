from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.lesson_execution import (
    ExerciseSubmissionRequest,
    ExerciseSubmissionResponse,
)
from app.services.lesson_execution_service import (
    LessonExecutionConflictError,
    LessonExecutionNotFoundError,
    submit_exercise_answer,
)


router = APIRouter(prefix="/users", tags=["Lesson Execution"])


@router.post(
    "/{user_id}/lessons/{lesson_id}/submit",
    response_model=ExerciseSubmissionResponse,
)
def submit_lesson_answer(
    user_id: int,
    lesson_id: int,
    submission: ExerciseSubmissionRequest,
    db: Session = Depends(get_db),
):
    try:
        return submit_exercise_answer(
            db,
            user_id,
            lesson_id,
            submission.exercise_id,
            submission.answer,
        )
    except LessonExecutionNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except LessonExecutionConflictError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc
