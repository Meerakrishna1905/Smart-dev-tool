from typing import Any
from sqlalchemy.orm import DeclarativeBase, declared_attr


class Base(DeclarativeBase):
    id: Any
    __name__: str

    # Generate __tablename__ automatically
    @declared_attr
    def __tablename__(cls) -> str:
        # Convert camelcase to snake_case for tables if necessary, or just lower case
        import re
        name = cls.__name__
        # Convert to snake_case
        snake = re.sub(r'(?<!^)(?=[A-Z])', '_', name).lower()
        # Add plural form if needed, or keep as is. Let's just use the snake case name directly.
        # But wait, the user's DB design has plural tables: api_documentations, endpoints, sdk_recommendations, generated_wrappers.
        # So we can just define tablename explicitly in the models to avoid magic naming bugs! That is much safer.
        return snake
