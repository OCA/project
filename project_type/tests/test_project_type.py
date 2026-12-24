# Copyright 2019 Onestein
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo.exceptions import AccessError, ValidationError
from odoo.fields import Command
from odoo.tests import Form, new_test_user

from odoo.addons.base.tests.common import BaseCommon


class TestProjectType(BaseCommon):
    _test_user_groups = None

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.cat = cls.env["project.type"].create({"name": "General"})
        cls.cat2 = cls.env["project.type"].create({"name": "Discussion"})
        cls.project_user = new_test_user(
            cls.env, login="project_type_user", groups="project.group_project_user"
        )
        cls.project_manager = new_test_user(
            cls.env,
            login="project_type_manager",
            groups="project.group_project_manager",
        )

    def test_complete_name(self):
        self.cat2.parent_id = self.cat.id
        self.assertEqual(self.cat.complete_name, "General")
        self.assertEqual(self.cat2.complete_name, "General / Discussion")

    def test_no_recursion(self):
        self.cat2.parent_id = self.cat.id
        with self.assertRaises(ValidationError):
            self.cat.parent_id = self.cat2.parent_id.id

    def test_no_indirect_recursion(self):
        self.cat2.parent_id = self.cat
        with self.assertRaises(ValidationError):
            self.cat.parent_id = self.cat2

    def test_type_kept_on_duplicate(self):
        self.cat.task_ok = True
        project = self.env["project.project"].create(
            {
                "name": "Typed project",
                "type_id": self.cat.id,
                "task_ids": [
                    Command.create({"name": "Typed task", "type_id": self.cat.id})
                ],
            }
        )
        project_copy = project.copy()
        self.assertEqual(project_copy.type_id, self.cat)
        self.assertEqual(project_copy.task_ids.type_id, self.cat)
        self.assertEqual(project.task_ids.copy().type_id, self.cat)

    def test_type_on_forms(self):
        project = self.env["project.project"].create({"name": "Typed project"})
        # The form is not saved, as other modules may add required fields to it
        project_form = Form(project, "project.edit_project")
        project_form.type_id = self.cat
        self.assertEqual(project_form.type_id, self.cat)
        self.cat2.task_ok = True
        task = self.env["project.task"].create(
            {"name": "Typed task", "project_id": project.id}
        )
        with Form(task, "project.view_task_form2") as task_form:
            task_form.type_id = self.cat2
        self.assertEqual(task.type_id, self.cat2)

    def test_access_project_user(self):
        project_type = self.cat.with_user(self.project_user)
        self.assertEqual(project_type.complete_name, "General")
        with self.assertRaises(AccessError):
            project_type.name = "Other"
        with self.assertRaises(AccessError):
            project_type.create({"name": "Other"})
        with self.assertRaises(AccessError):
            project_type.unlink()

    def test_access_project_manager(self):
        ProjectType = self.env["project.type"].with_user(self.project_manager)
        project_type = ProjectType.create({"name": "New type"})
        project_type.name = "Renamed type"
        self.assertEqual(project_type.complete_name, "Renamed type")
        project_type.unlink()
        self.assertFalse(project_type.exists())
