# Copyright 2026 INVITU (<https://www.invitu.com>)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import Command
from odoo.tests import TransactionCase
from odoo.tools.safe_eval import safe_eval

from odoo.addons.base.tests.common import DISABLED_MAIL_CONTEXT


class TestProjectTask(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env = cls.env(context=dict(cls.env.context, **DISABLED_MAIL_CONTEXT))
        cls.partner = cls.env["res.partner"].create({"name": "Customer"})
        cls.product = cls.env["product.product"].create(
            {"name": "Service", "type": "service", "service_tracking": "no"}
        )
        cls.order_1 = cls._create_confirmed_order()
        cls.order_2 = cls._create_confirmed_order()
        cls.project_with_order = cls._create_project(cls.order_1.order_line)
        cls.project_without_order = cls._create_project()

    @classmethod
    def _create_confirmed_order(cls):
        order = cls.env["sale.order"].create(
            {
                "partner_id": cls.partner.id,
                "order_line": [Command.create({"product_id": cls.product.id})],
            }
        )
        order.action_confirm()
        return order

    @classmethod
    def _create_project(cls, sale_line=None):
        return cls.env["project.project"].create(
            {
                "name": "Project",
                "allow_billable": True,
                "partner_id": cls.partner.id,
                "sale_line_id": sale_line.id if sale_line else False,
            }
        )

    def _search_proposed_lines(self, project):
        task = self.env["project.task"].create(
            {"name": "Task", "project_id": project.id, "partner_id": self.partner.id}
        )
        domain = task._fields["sale_line_id"]._description_domain(self.env)
        eval_context = {
            "partner_id": task.partner_id.id,
            "project_sale_order_id": task.project_sale_order_id.id,
        }
        test_lines = (self.order_1 | self.order_2).order_line
        return (
            self.env["sale.order.line"].search(safe_eval(domain, eval_context))
            & test_lines
        )

    def test_project_with_order(self):
        self.assertEqual(
            self._search_proposed_lines(self.project_with_order),
            self.order_1.order_line,
        )

    def test_project_without_order(self):
        self.assertEqual(
            self._search_proposed_lines(self.project_without_order),
            (self.order_1 | self.order_2).order_line,
        )
