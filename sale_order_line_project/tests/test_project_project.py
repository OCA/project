# Copyright 2026 Solvos Consultoría Informática
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo.tests import TransactionCase, tagged


@tagged("-at_install", "post_install")
class TestProjectProjectSaleOrderLines(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.partner = cls.env["res.partner"].create({"name": "Test Customer"})
        cls.plan = cls.env["account.analytic.plan"].create({"name": "Test Plan"})
        cls.account = cls.env["account.analytic.account"].create(
            {
                "name": "Test Analytic Account",
                "partner_id": cls.partner.id,
                "plan_id": cls.plan.id,
            }
        )
        cls.other_account = cls.env["account.analytic.account"].create(
            {
                "name": "Other Analytic Account",
                "partner_id": cls.partner.id,
                "plan_id": cls.plan.id,
            }
        )
        cls.project = cls.env["project.project"].create(
            {
                "name": "Test Project",
                "partner_id": cls.partner.id,
                "account_id": cls.account.id,
            }
        )
        cls.project_no_account = cls.env["project.project"].create(
            {
                "name": "Project Without Account",
                "partner_id": cls.partner.id,
            }
        )
        cls.product = cls.env["product.product"].create(
            {
                "name": "Test Service",
                "type": "service",
                "list_price": 100.0,
            }
        )

        cls.sale_order = cls._create_sale_order(cls.account)
        cls.sale_line = cls.env["sale.order.line"].create(
            {
                "order_id": cls.sale_order.id,
                "product_id": cls.product.id,
                "name": "Confirmed sale line",
                "product_uom_qty": 1.0,
                "price_unit": 100.0,
            }
        )
        cls.sale_order.action_confirm()

        cls.draft_order = cls._create_sale_order(cls.account)
        cls.draft_line = cls.env["sale.order.line"].create(
            {
                "order_id": cls.draft_order.id,
                "product_id": cls.product.id,
                "name": "Draft sale line",
                "product_uom_qty": 1.0,
                "price_unit": 100.0,
            }
        )

        cls.cancelled_order = cls._create_sale_order(cls.account)
        cls.cancelled_line = cls.env["sale.order.line"].create(
            {
                "order_id": cls.cancelled_order.id,
                "product_id": cls.product.id,
                "name": "Cancelled sale line",
                "product_uom_qty": 1.0,
                "price_unit": 100.0,
            }
        )
        cls.cancelled_order.action_confirm()
        cls.cancelled_order.write({"state": "cancel"})

    @classmethod
    def _create_sale_order(cls, account):
        order_project = cls.env["project.project"].create(
            {
                "name": "Sale Project",
                "partner_id": cls.partner.id,
                "account_id": account.id,
            }
        )
        return cls.env["sale.order"].create(
            {
                "partner_id": cls.partner.id,
                "project_id": order_project.id,
            }
        )

    def test_get_sale_order_lines(self):
        lines = self.project._get_sale_order_lines()

        self.assertIn(self.sale_line, lines)
        self.assertNotIn(self.draft_line, lines)
        self.assertNotIn(self.cancelled_line, lines)

    def test_sale_order_line_count(self):
        self.project._compute_sale_order_line_count()
        self.assertEqual(self.project.sale_order_line_count, 1)

        second_line = self.env["sale.order.line"].create(
            {
                "order_id": self.sale_order.id,
                "product_id": self.product.id,
                "name": "Second confirmed sale line",
                "product_uom_qty": 1.0,
                "price_unit": 50.0,
            }
        )
        self.project.invalidate_recordset(["sale_order_line_count"])
        self.project._compute_sale_order_line_count()
        self.assertEqual(self.project.sale_order_line_count, 2)

        self.project.account_id = self.other_account
        self.project._compute_sale_order_line_count()
        self.assertEqual(self.project.sale_order_line_count, 0)
        self.assertFalse(
            second_line.order_id.project_account_id == self.project.account_id
        )

    def test_action_open_one_sale_order_line(self):
        action = self.project.action_open_sale_order_lines()

        self.assertEqual(action["res_model"], "sale.order.line")
        self.assertEqual(action["domain"], [("id", "in", [self.sale_line.id])])
        self.assertEqual(action["res_id"], self.sale_line.id)
        self.assertEqual(action["view_mode"], "form")
        self.assertEqual(action["views"], [(False, "form")])
        self.assertEqual(action["context"]["default_partner_id"], self.partner.id)

    def test_action_open_multiple_sale_order_lines(self):
        self.env["sale.order.line"].create(
            {
                "order_id": self.sale_order.id,
                "product_id": self.product.id,
                "name": "Another confirmed sale line",
                "product_uom_qty": 1.0,
                "price_unit": 25.0,
            }
        )

        action = self.project.action_open_sale_order_lines()

        self.assertEqual(action["view_mode"], "list,form")
        self.assertEqual(action["views"], [(False, "list"), (False, "form")])
        self.assertFalse(action.get("res_id"))
        line_ids = self.project._get_sale_order_lines().ids
        self.assertEqual(action["domain"], [("id", "in", line_ids)])
