# Copyright 2026 Antoni Marroig (APSL) <amarroig@apsl.net>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo.tests.common import TransactionCase, tagged
from odoo.tools.safe_eval import safe_eval

TASK_ACTIONS = (
    "project.action_view_all_task",
    "project.action_view_task",
    "project.act_project_project_2_project_task_all",
)


@tagged("post_install", "-at_install")
class TestShowSubtasks(TransactionCase):
    def setUp(self):
        super().setUp()
        self.project = self.env["project.project"].create({"name": "Test project"})
        self.parent = self.env["project.task"].create(
            {"name": "Parent", "project_id": self.project.id}
        )
        self.subtask = self.env["project.task"].create(
            {
                "name": "Subtask",
                "parent_id": self.parent.id,
                "project_id": self.project.id,
            }
        )

    def test_subtask_is_in_task_list_actions_domain(self):
        self.assertFalse(self.subtask.display_in_project)
        for xmlid in TASK_ACTIONS:
            with self.subTest(action=xmlid):
                action = self.env.ref(xmlid)
                domain = safe_eval(
                    action.domain or "[]", {"active_id": self.project.id}
                )
                found = self.env["project.task"].search(
                    domain + [("id", "=", self.subtask.id)]
                )
                self.assertEqual(found, self.subtask)

    def test_subtask_found_by_id_in_task_list(self):
        action = self.env.ref("project.action_view_all_task")
        domain = safe_eval(action.domain or "[]")
        found = self.env["project.task"].search(domain + [("id", "=", self.subtask.id)])
        self.assertEqual(found, self.subtask)
