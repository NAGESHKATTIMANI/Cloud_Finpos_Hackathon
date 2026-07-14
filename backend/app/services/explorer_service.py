"""Application and resource read-model service."""

from app.repositories.explorer_repository import ExplorerRepository
from app.schemas.filters import GlobalFilters


class ExplorerService:
    def __init__(self, repository: ExplorerRepository):
        self.repository = repository

    def list_applications(self, filters: GlobalFilters) -> list[dict]:
        return self.repository.list_applications(filters)

    def list_resources(self, filters: GlobalFilters) -> list[dict]:
        return self.repository.list_resources(filters)
