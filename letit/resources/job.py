from __future__ import annotations
from typing import TYPE_CHECKING, Optional
from requests_toolbelt.multipart.encoder import MultipartEncoder

from letit.schemas.job import JobCategory, JobExperienceLevel, JobLocation, JobType, UserJobCreatedByUserResponse

if TYPE_CHECKING:
    from ..client import LetIt


class JobResource:
    def __init__(self, client: "LetIt"):
        self._client = client

    def client_create_user_job_with_company(
        self,
        company_name: str,
        company_description: str,
        company_website: str,
        job_title: str,
        job_description: str,
        job_how_to_apply: str,
        company_logo: Optional[tuple] = None,
        company_location: Optional[str] = None,
        job_location: JobLocation = JobLocation.REMOTE,
        job_type: JobType = JobType.FULLTIME,
        job_category: JobCategory = JobCategory.PROGRAMMING,
        job_experience_level: JobExperienceLevel = JobExperienceLevel.ALL,
        job_minimum_salary: Optional[int] = None,
        job_maximum_salary: Optional[int] = None,
        job_pay_in_cryptocurrency: bool = False,
        job_skills: Optional[str] = None,
    ) -> UserJobCreatedByUserResponse:
        """
        Creates a job post with its company.

        Args:
            company_name: Name of the company.
            company_description: Description of the company.
            company_website: Website of the company.
            job_title: Title of the job.
            job_description: Full description of the job.
            job_how_to_apply: URL or instructions to apply.
            company_logo: Tuple (filename, file_object, mime_type). The server refuses a job without a logo.
            company_location: Location of the company, optional.
            job_location: REMOTE, ONSITE or HYBRID. Default: REMOTE.
            job_type: FULLTIME, PARTTIME, CONTRACT, FREELANCE, INTERNSHIP. Default: FULLTIME.
            job_category: Category of the job. Default: PROGRAMMING.
            job_experience_level: Experience level. Default: ALL.
            job_minimum_salary: Minimum salary, optional.
            job_maximum_salary: Maximum salary, optional.
            job_pay_in_cryptocurrency: Pay in cryptocurrency. Default: False.
            job_skills: Comma-separated skills, optional.

        Returns:
            UserJobCreatedByUserResponse with slug.
        """
        fields = {
            "company_name": company_name,
            "company_description": company_description,
            "company_website": company_website,
            "job_title": job_title,
            "job_description": job_description,
            "job_how_to_apply": job_how_to_apply,
            "job_location": job_location,
            "job_type": job_type,
            "job_category": job_category,
            "job_experience_level": job_experience_level,
            "job_pay_in_cryptocurrency": str(job_pay_in_cryptocurrency).lower(),
        }

        if company_logo:
            fields["company_logo"] = company_logo
        if company_location:
            fields["company_location"] = company_location
        if job_minimum_salary is not None:
            fields["job_minimum_salary"] = str(job_minimum_salary)
        if job_maximum_salary is not None:
            fields["job_maximum_salary"] = str(job_maximum_salary)
        if job_skills:
            fields["job_skills"] = job_skills

        m = MultipartEncoder(fields=fields)

        response = self._client._request(
            "POST",
            "/api/v1/client/job",
            data=m,
            headers={"Content-Type": m.content_type},
        )

        return UserJobCreatedByUserResponse(**response.json())

    def client_delete_job(self, slug: str) -> None:
        """
        Deletes a job post by its slug.

        Args:
            slug: Slug of the job post.

        Returns:
            None.
        """
        self._client._request(
            "DELETE",
            "/api/v1/client/job",
            json={"slug": slug},
        )
