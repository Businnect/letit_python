from __future__ import annotations
from typing import TYPE_CHECKING, Optional
from letit.schemas.blog import BlogResponse, BlogListResponse

if TYPE_CHECKING:
    from ..client import LetIt


class BlogResource:
    def __init__(self, client: "LetIt"):
        self._client = client

    def client_get_admin_blog(self, slug: str) -> Optional[BlogResponse]:
        """
        Returns one published article.

        Args:
            slug: Slug of the article.

        Returns:
            BlogResponse, or None when no article has that slug.
        """
        response = self._client._request("GET", "/api/v1/client/admin/blog", params={"slug": slug})
        data = response.json()
        if data is None:
            return None
        return BlogResponse(**data)

    def client_list_admin_blogs(self) -> BlogListResponse:
        """
        Returns the published articles.

        Returns:
            BlogListResponse with list, total_list and total_pages.
        """
        response = self._client._request("GET", "/api/v1/client/admin/blog/list")
        return BlogListResponse(**response.json())
