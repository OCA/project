# Copyright 2024-2025 Tecnativa - Víctor Martínez
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
from unittest.mock import patch

from odoo.exceptions import UserError, ValidationError

from odoo.addons.base.tests.common import BaseCommon


class TestProjectTagHierarchy(BaseCommon):
    _test_user_groups = None

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.tag_1 = cls.env["project.tags"].create({"name": "Tag 1"})
        cls.tag_2 = cls.env["project.tags"].create(
            {"name": "Tag 2", "parent_id": cls.tag_1.id}
        )
        cls.tag_3 = cls.env["project.tags"].create(
            {"name": "Tag 3", "parent_id": cls.tag_2.id}
        )

    def test_project_tag_name_get(self):
        self.assertEqual(self.tag_1.display_name, "Tag 1")
        self.assertEqual(self.tag_2.display_name, "Tag 1 / Tag 2")
        self.assertEqual(self.tag_3.display_name, "Tag 1 / Tag 2 / Tag 3")

    def test_project_tag_no_recursion(self):
        with self.assertRaises(UserError):
            self.tag_1.parent_id = self.tag_3.id

    def test_check_parent_id_raises_validation_error(self):
        with (
            patch.object(type(self.tag_1), "_has_cycle", return_value=True),
            self.assertRaises(ValidationError),
        ):
            self.tag_1._check_parent_id()
