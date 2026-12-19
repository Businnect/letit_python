import json
import os
import threading
import unittest
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, HTTPServer

import requests

from letit import LetIt
from letit.schemas.blog import BlogCategory
from letit.schemas.job import JobLocation, JobType
from letit.schemas.micropost import PostType

ROW = json.loads("""{"title":"T","slug":"t","body":"B","category":"GUIDE","summary":"","cover":null,"is_featured":false,"is_unlisted":false,"language":"en","updated_at":null,"author":null,"published_at":"2026-12-01T00:00:00"}""")


@contextmanager
def mock(status, body):
    """A local server that answers every call with a fixed status and body and records the last request."""
    seen = {}

    class Handler(BaseHTTPRequestHandler):
        def answer(self):
            seen["body"] = self.rfile.read(int(self.headers.get("Content-Length") or 0))
            seen["line"] = self.command + " " + self.path
            seen["token"] = self.headers.get("USER-API-TOKEN")
            out = b"" if status == 204 else json.dumps(body).encode()
            self.send_response(status)
            if status != 204:
                self.send_header("Content-Length", str(len(out)))
            self.end_headers()
            self.wfile.write(out)

        do_GET = do_POST = do_PATCH = do_DELETE = answer

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        yield LetIt("test-token", base_url="http://127.0.0.1:%d" % server.server_port), seen
    finally:
        server.shutdown()
        server.server_close()


class Tests(unittest.TestCase):
    def assert_fields(self, seen, **fields):
        for name, value in fields.items():
            self.assertIn(('name="%s"\r\n\r\n%s\r\n' % (name, value)).encode(), seen["body"])

    def test_star_import(self):
        names = {}
        exec("from letit import *", names)
        self.assertIs(names["LetIt"], LetIt)

    def test_create_post(self):
        with mock(201, {"public_id": "p1", "link": "/post/p1"}) as (client, seen):
            post = client.micropost.client_create_micropost(title="Hello", body="First post")
            self.assertEqual((post.public_id, post.link), ("p1", "/post/p1"))
            self.assertEqual((seen["line"], seen["token"]), ("POST /api/v1/client/micropost", "test-token"))
            self.assert_fields(seen, title="Hello", post_type="TEXT", allow_comments="true", is_draft="false")

    def test_create_comment_with_file(self):
        with mock(201, {"public_id": "p2", "link": "/post/p2"}) as (client, seen):
            client.micropost.client_create_micropost(
                body="Nice", post_type=PostType.MEDIA, parent_micropost_public_id="p1",
                parent_micropost_comment_public_id="c1", file=("a.png", b"abc", "image/png"))
            self.assert_fields(seen, post_type="MEDIA", parent_micropost_public_id="p1", parent_micropost_comment_public_id="c1")
            self.assertIn(b'name="file"; filename="a.png"\r\nContent-Type: image/png\r\n\r\nabc\r\n', seen["body"])

    def test_delete_and_vote_name_the_post_in_the_body(self):
        with mock(204, None) as (client, seen):
            client.micropost.client_delete_micropost("p1")
            self.assertEqual((seen["line"], json.loads(seen["body"])), ("DELETE /api/v1/client/micropost", {"public_id": "p1"}))
        with mock(200, {"user_voted": True}) as (client, seen):
            self.assertTrue(client.micropost.client_vote_micropost("p1").user_voted)
            self.assertEqual((seen["line"], json.loads(seen["body"])), ("PATCH /api/v1/client/micropost/vote", {"public_id": "p1"}))

    def test_job(self):
        with mock(201, {"slug": "dev-acme"}) as (client, seen):
            job = client.job.client_create_user_job_with_company(
                company_name="Acme", company_description="Tools", company_website="https://acme.example", job_title="Dev",
                job_description="Code", job_how_to_apply="By mail", company_logo=("a.png", b"abc", "image/png"),
                job_location=JobLocation.HYBRID, job_type=JobType.PARTTIME, job_minimum_salary=10)
            self.assertEqual((job.slug, seen["line"]), ("dev-acme", "POST /api/v1/client/job"))
            self.assert_fields(seen, company_name="Acme", job_location="HYBRID", job_type="PARTTIME", job_minimum_salary="10")
            self.assertIn(b'name="company_logo"; filename="a.png"', seen["body"])
        with mock(204, None) as (client, seen):
            client.job.client_delete_job("dev-acme")
            self.assertEqual((seen["line"], json.loads(seen["body"])), ("DELETE /api/v1/client/job", {"slug": "dev-acme"}))

    def test_blog(self):
        with mock(200, {"list": [ROW], "total_list": 1, "total_pages": 1}) as (client, seen):
            self.assertIs(client.blog.client_list_admin_blogs().list[0].category, BlogCategory.GUIDE)
            self.assertEqual(seen["line"], "GET /api/v1/client/admin/blog/list")
        with mock(200, ROW) as (client, seen):
            self.assertEqual(client.blog.client_get_admin_blog("t").title, "T")
            self.assertEqual(seen["line"], "GET /api/v1/client/admin/blog?slug=t")
        with mock(200, None) as (client, _):
            self.assertIsNone(client.blog.client_get_admin_blog("none"))

    def test_error(self):
        with mock(401, {"detail": "USER-API-TOKEN is not valid"}) as (client, _):
            with self.assertRaises(requests.HTTPError):
                client.blog.client_list_admin_blogs()

    @unittest.skipUnless(os.environ.get("LETIT_TEST_TOKEN"), "LETIT_TEST_TOKEN not set")
    def test_live_smoke_read_only(self):
        self.assertGreaterEqual(LetIt(os.environ["LETIT_TEST_TOKEN"]).blog.client_list_admin_blogs().total_list, 0)


if __name__ == "__main__":
    unittest.main()
