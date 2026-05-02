"""DemandIQ pagination utilities."""
from dataclasses import dataclass
from typing import TypeVar, Generic, List
from fastapi import Query


@dataclass
class PaginationParams:
    """Holds page/page_size and computes offset/limit."""

    page: int = 1
    page_size: int = 20

    @property
    def offset(self) -> int:
        """Zero-based offset for SQL queries."""
        return (self.page - 1) * self.page_size

    @property
    def limit(self) -> int:
        """Number of records to fetch (alias for page_size)."""
        return self.page_size


T = TypeVar("T")


class PaginatedResponse(Generic[T]):
    """Generic paginated response wrapper."""

    def __init__(self, items: List[T], total: int, params: PaginationParams):
        self.items = items
        self.total = total
        self.page = params.page
        self.page_size = params.page_size
        self.total_pages = (total + params.page_size - 1) // params.page_size

    def dict(self) -> dict:
        """Return a plain dict representation suitable for JSON serialisation."""
        return {
            "items": self.items,
            "total": self.total,
            "page": self.page,
            "page_size": self.page_size,
            "total_pages": self.total_pages,
        }


def get_pagination_params(
    page: int = Query(default=1, ge=1, description="Page number (1-indexed)"),
    page_size: int = Query(default=20, ge=1, le=100, description="Number of items per page"),
) -> PaginationParams:
    """FastAPI dependency that extracts pagination query parameters."""
    return PaginationParams(page=page, page_size=page_size)
