# Copyright 2017 - 2018 Modoolar <info@modoolar.com>
# License LGPLv3.0 or later (https://www.gnu.org/licenses/lgpl-3.0.en.html).

from .test_common import HttpTestCommon


class TestController(HttpTestCommon):
    def test_01_project_browse(self):
        self.authenticate("admin", "admin")
        response = self.url_open("/projects/" + self.project_1.key)
        self.assertEqual(response.status_code, 200)
        self.assertIn("/odoo/", response.url)
        self.assertIn(f"/{self.project_1._name}", response.url)
        self.assertIn(f"/{self.project_1.id}", response.url)

    def test_02_task_browse(self):
        self.authenticate("admin", "admin")
        response = self.url_open("/tasks/" + self.task11.key)
        self.assertEqual(response.status_code, 200)
        self.assertIn("/odoo/", response.url)
        self.assertIn(f"/tasks/{self.task11.id}", response.url)

    def test_03_project_browse_portal(self):
        self.authenticate(self.user_portal.login, self.user_portal.login)
        response = self.url_open("/projects/" + self.project_1.key)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.url.endswith("/my"))
        self.env["project.collaborator"].sudo().create(
            {
                "project_id": self.project_1.id,
                "partner_id": self.portal_partner.id,
            }
        )
        response = self.url_open("/projects/" + self.project_1.key)
        self.assertEqual(response.status_code, 200)
        self.assertIn(f"/my/projects/{self.project_1.id}", response.url)

    def test_04_task_browse_portal(self):
        self.authenticate(self.user_portal.login, self.user_portal.login)
        project = self.task11.project_id
        self.assertEqual(project.privacy_visibility, "portal")
        self.assertNotIn(self.task11.message_partner_ids, self.portal_partner)
        response = self.url_open("/tasks/" + self.task11.key)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.url.endswith("/my"))
        self.task11.sudo().message_partner_ids += self.portal_partner
        response = self.url_open("/tasks/" + self.task11.key)
        self.assertEqual(response.status_code, 200)
        self.assertIn(f"/my/tasks/{self.task11.id}", response.url)

    def test_portal_key_readable(self):
        Task = self.env["project.task"].with_user(self.user_portal)
        self.assertIn("key", Task.TASK_PORTAL_READABLE_FIELDS)

    def test_portal_search_by_key(self):
        self.env["project.collaborator"].sudo().create(
            {
                "project_id": self.project_1.id,
                "partner_id": self.user_portal.partner_id.id,
            }
        )
        self.authenticate(self.user_portal.login, self.user_portal.login)
        response = self.url_open(f"/my/tasks?search_in=key&search={self.task11.key}")
        self.assertEqual(response.status_code, 200)
        self.assertIn(self.task11.key, response.text)
        self.assertNotIn(self.task12.key, response.text)
