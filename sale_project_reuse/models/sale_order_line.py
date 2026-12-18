# Copyright 2026 glueckkanja AG
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl-3.0)

from odoo import models


class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    def _get_reuse_project_lines(self):
        """Lines whose product asks to reuse the project of the customer.

        The flag is only cleared in the product form: it is ignored on products
        whose *Create on Order* no longer supports it.
        """
        return self.filtered(
            lambda line: line.product_id.reuse_project
            and line.product_id.reuse_project_visible
        )

    def _timesheet_service_generation(self):
        """Reuse the project of the customer instead of generating a new one.

        Odoo only skips the generation of a project when the line already has
        one, so the project of the order is assigned upfront. Odoo also calls
        this method for a line added to a confirmed order: the project of the
        customer is fetched here, and a generated one is remembered here.
        """
        # The lines for which Odoo generates something: the project of the
        # customer must not be set on an order by a line which generates nothing
        lines_to_reuse = self._get_reuse_project_lines().filtered(
            lambda sol: sol.is_service
            and not (sol._is_line_optional() and sol.product_uom_qty == 0)
        )
        orders = lines_to_reuse.order_id
        for order in orders:
            order._apply_reuse_project()
        for line in lines_to_reuse:
            if not line.project_id and line.order_id.project_id:
                line.project_id = line.order_id.project_id
        res = super()._timesheet_service_generation()
        for order in orders:
            order._remember_reuse_project()
        return res
