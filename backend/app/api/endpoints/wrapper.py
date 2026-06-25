import logging
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_db
from app.schemas.wrapper import GenerateWrapperRequest, WrapperResponse, WrapperDetailResponse
from app.services.wrapper_generator import wrapper_generator_service
from app.repositories.wrapper import wrapper_repo

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/generate-wrapper", response_model=WrapperResponse)
async def generate_wrapper(
    payload: GenerateWrapperRequest, db: AsyncSession = Depends(get_db)
):
    """
    Generates a ready-to-use API wrapper client in the selected language.
    """
    try:
        code = await wrapper_generator_service.generate(
            db, language=payload.language, endpoint_ids=payload.endpoint_ids
        )
        return WrapperResponse(generated_code=code)
    except ValueError as ve:
        logger.warning(f"Validation error generating wrapper: {ve}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(ve)
        )
    except Exception as e:
        logger.error(f"Error generating client wrapper: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred during wrapper generation: {str(e)}"
        )


@router.get("/wrapper/{wrapper_id}", response_model=WrapperDetailResponse)
async def get_wrapper(
    wrapper_id: int, db: AsyncSession = Depends(get_db)
):
    """
    Retrieves a previously generated wrapper client by ID.
    """
    wrapper = await wrapper_repo.get(db, wrapper_id)
    if not wrapper:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Generated wrapper with ID {wrapper_id} not found."
        )
    return WrapperDetailResponse.model_validate(wrapper)
