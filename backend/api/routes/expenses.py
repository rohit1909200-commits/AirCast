from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from backend.core.deps import get_current_user
from backend.db.deps import get_db
from backend.models.user import User
from backend.schemas.trip_expense import (
    TripExpenseCreate,
    TripExpenseUpdate,
    TripExpenseResponse,
    TripExpenseSummary,
)
from backend.services.trip_expense_service import (
    create_expense,
    get_trip_expenses,
    get_expense_by_id,
    update_expense,
    delete_expense,
    get_trip_expense_summary,
    generate_trip_estimates,
)


router = APIRouter(
    prefix="/expenses",
    tags=["Trip Expenses"],
)
@router.post(
    "/trips/{trip_id}/generate-estimates",
    response_model=list[TripExpenseResponse],
)
def generate_estimates(
    trip_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return generate_trip_estimates(db, trip_id, current_user.id)
    except LookupError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to generate expense estimates.",
        ) from exc


@router.post(
    "/",
    response_model=TripExpenseResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_expense(
    expense_data: TripExpenseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return create_expense(
            db,
            current_user.id,
            expense_data.model_dump(),
        )
    except LookupError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc
    except IntegrityError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Expense could not be created due to a database conflict.",
        ) from exc
    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="A database error occurred while creating the expense.",
        ) from exc


@router.get(
    "/trips/{trip_id}",
    response_model=list[TripExpenseResponse],
)
def list_trip_expenses(
    trip_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return get_trip_expenses(db, trip_id, current_user.id)
    except LookupError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="A database error occurred while retrieving expenses.",
        ) from exc


@router.get(
    "/trips/{trip_id}/summary",
    response_model=TripExpenseSummary,
)
def trip_expense_summary(
    trip_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return get_trip_expense_summary(
            db,
            trip_id,
            current_user.id,
        )
    except LookupError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="A database error occurred while calculating the expense summary.",
        ) from exc


@router.get(
    "/{expense_id}",
    response_model=TripExpenseResponse,
)
def get_expense(
    expense_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return get_expense_by_id(db, expense_id, current_user.id)
    except LookupError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="A database error occurred while retrieving the expense.",
        ) from exc


@router.put(
    "/{expense_id}",
    response_model=TripExpenseResponse,
)
def edit_expense(
    expense_id: int,
    expense_data: TripExpenseUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        expense = get_expense_by_id(
            db,
            expense_id,
            current_user.id,
        )

        return update_expense(
            db,
            expense,
            expense_data.model_dump(exclude_unset=True),
        )
    except LookupError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc
    except IntegrityError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Expense could not be updated due to a database conflict.",
        ) from exc
    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="A database error occurred while updating the expense.",
        ) from exc


@router.delete(
    "/{expense_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_expense(
    expense_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        expense = get_expense_by_id(
            db,
            expense_id,
            current_user.id,
        )

        delete_expense(db, expense)
        return None

    except LookupError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="A database error occurred while deleting the expense.",
        ) from exc
