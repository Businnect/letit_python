from __future__ import annotations
from typing import TYPE_CHECKING, Optional
from requests_toolbelt.multipart.encoder import MultipartEncoder

from letit.schemas.micropost import PostType
from letit.schemas.common import CreatedWithPublicIdAndLinkResponse, VoteResponse

if TYPE_CHECKING:
    from ..client import LetIt


class MicropostResource:
    def __init__(self, client: "LetIt"):
        self._client = client

    def client_create_micropost(
        self,
        body: str,
        title: Optional[str] = None,
        post_type: PostType = PostType.TEXT,
        community_name: Optional[str] = None,
        parent_micropost_public_id: Optional[str] = None,
        parent_micropost_comment_public_id: Optional[str] = None,
        allow_comments: bool = True,
        is_draft: bool = False,
        file: Optional[tuple] = None,
    ) -> CreatedWithPublicIdAndLinkResponse:
        """
        Creates a post or a comment.

        Args:
            body: Content of the post.
            title: Required for original posts.
            post_type: TEXT or MEDIA. Default: TEXT.
            community_name: Community to post in, optional.
            parent_micropost_public_id: Post to comment on.
            parent_micropost_comment_public_id: Comment to respond to.
            allow_comments: Whether comments are allowed. Default: True.
            is_draft: Save as a draft. Default: False.
            file: Tuple (filename, file_object, mime_type) for MEDIA posts.

        Returns:
            CreatedWithPublicIdAndLinkResponse with public_id and link.
        """
        fields = {
            "body": body,
            "post_type": post_type,
            "allow_comments": str(allow_comments).lower(),
            "is_draft": str(is_draft).lower(),
        }

        if title:
            fields["title"] = title
        if community_name:
            fields["community_name"] = community_name
        if parent_micropost_public_id:
            fields["parent_micropost_public_id"] = parent_micropost_public_id
        if parent_micropost_comment_public_id:
            fields["parent_micropost_comment_public_id"] = parent_micropost_comment_public_id
        if file:
            fields["file"] = file

        m = MultipartEncoder(fields=fields)

        response = self._client._request(
            "POST",
            "/api/v1/client/micropost",
            data=m,
            headers={"Content-Type": m.content_type},
        )

        return CreatedWithPublicIdAndLinkResponse(**response.json())

    def client_delete_micropost(self, public_id: str) -> None:
        """
        Deletes a post by its public_id.

        Args:
            public_id: Public ID of the post to delete.

        Returns:
            None.
        """
        self._client._request(
            "DELETE",
            "/api/v1/client/micropost",
            json={"public_id": public_id},
        )

    def client_vote_micropost(self, public_id: str) -> VoteResponse:
        """
        Votes on a post, or takes the vote back.

        Args:
            public_id: Public ID of the post.

        Returns:
            VoteResponse with user_voted.
        """
        response = self._client._request(
            "PATCH",
            "/api/v1/client/micropost/vote",
            json={"public_id": public_id},
        )
        return VoteResponse(**response.json())
