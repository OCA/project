# Copyright 2026 glueckkanja AG
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl-3.0)

from odoo import api, models


class SaleOrder(models.Model):
    _inherit = "sale.order"

    def _get_reuse_project(self):
        """Project to reuse of the customer, unless it is archived."""
        self.ensure_one()
        project = self.partner_id.commercial_partner_id.reuse_project_id
        # Salesmen may not have read access on the project
        return project.filtered(lambda project: project.sudo().active)

    def _apply_reuse_project(self):
        """Set the customer's project on the order, without overwriting."""
        self.ensure_one()
        if self.project_id or not self.order_line._get_reuse_project_lines():
            return
        self.project_id = self._get_reuse_project()

    def _reset_reuse_project(self):
        """Take back a project which is the project to reuse of another customer."""
        self.ensure_one()
        partner = self.partner_id.commercial_partner_id
        if (
            not self.project_id
            or self.project_id == partner.reuse_project_id
            or not self.order_line._get_reuse_project_lines()
        ):
            return
        if partner.search_count(
            [("reuse_project_id", "in", self.project_id.ids)], limit=1
        ):
            self.project_id = False

    def _remember_reuse_project(self):
        """Store the project of the order as the customer's project to reuse.

        A project to reuse which was archived in the meantime is replaced.
        """
        self.ensure_one()
        partner = self.partner_id.commercial_partner_id
        if (
            self._get_reuse_project()
            or not self.project_id
            or not self.order_line._get_reuse_project_lines()
        ):
            return
        # Salesmen may not have write access on the customer
        partner.sudo().reuse_project_id = self.project_id

    def _reset_archived_reuse_project(self):
        """Drop the customer's project from a quotation when it was archived.

        The project proposed on the quotation may be archived before the order
        is confirmed. Lines which already use it keep it.
        """
        self.ensure_one()
        project = self.project_id
        if (
            not project
            or project != self.partner_id.commercial_partner_id.reuse_project_id
            # Salesmen may not have read access on the project
            or project.sudo().active
            or project in self.order_line.project_id
            or not self.order_line._get_reuse_project_lines()
        ):
            return
        self.project_id = False

    @api.onchange("order_line")
    def _onchange_order_line_reuse_project(self):
        self._apply_reuse_project()

    @api.onchange("partner_id")
    def _onchange_partner_id_reuse_project(self):
        """Propose the project of the new customer instead of the previous one."""
        self._reset_reuse_project()
        self._apply_reuse_project()

    def _action_confirm(self):
        """Reuse the customer's project, or remember the one of this order."""
        reused_project_companies = {}
        for order in self:
            order._reset_archived_reuse_project()
            order._apply_reuse_project()
            if order.project_id and order.order_line._get_reuse_project_lines():
                # Salesmen may not have access on the project
                project = order.project_id.sudo()
                reused_project_companies[project] = project.company_id
        res = super()._action_confirm()
        # Odoo sets the company of the project template of a product on the only
        # project of an order, as it normally generates that project from the
        # template. A project the order already had, the one of the customer
        # or one chosen by hand, keeps the company it had.
        for project, company in reused_project_companies.items():
            if project.company_id != company:
                project.company_id = company
        for order in self:
            order._remember_reuse_project()
        return res
