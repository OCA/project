# Copyright 2023 Quartile Limited
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

import re

from odoo.addons.base.tests.common import BaseCommon


class TestProjectTaskID(BaseCommon):
    _test_user_groups = None

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.ProjectTask = cls.env["project.task"]
        cls.project_task = cls.ProjectTask.create(
            {
                "name": "Test task",
            }
        )
        cls.other_task = cls.ProjectTask.create(
            {
                "name": "Other task",
            }
        )

    def test_name_search(self):
        # Test searching by name
        tasks = self.ProjectTask.name_search("Test task")
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0][0], self.project_task.id)

        # Test searching by ID
        tasks = self.ProjectTask.name_search(str(self.project_task.id))
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0][0], self.project_task.id)

    def test_name_search_domain_keyword(self):
        tasks = self.ProjectTask.name_search(
            "Test task",
            domain=[("id", "=", self.project_task.id)],
        )
        self.assertEqual(
            tasks, [(self.project_task.id, self.project_task.display_name)]
        )

        tasks = self.ProjectTask.name_search(
            "Test task",
            domain=[("id", "=", self.other_task.id)],
        )
        self.assertFalse(tasks)

    def test_display_name(self):
        display_name = self.project_task.display_name
        task_id = self.project_task.id
        # Checking for the task ID and "Test task" anywhere in the string
        pattern = re.compile(rf"\[{task_id}\].*Test task")
        self.assertTrue(pattern.search(display_name))

    def test_display_name_without_id(self):
        task = self.ProjectTask.new({"name": "Draft task"})
        task._compute_display_name()
        self.assertEqual(task.display_name, "Draft task")
