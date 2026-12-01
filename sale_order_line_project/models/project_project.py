# © 2026 Solvos Consultoría Informática (<http://www.solvos.es>)
# License AGPL-3 - See http://www.gnu.org/licenses/agpl-3.0.html

from odoo import _, api, fields, models


class ProjectProject(models.Model):
    _inherit = "project.project"

    sale_order_line_count = fields.Integer(
        compute="_compute_sale_order_line_count",
    )

    def _get_sale_order_lines(self):
        self.ensure_one()
        if not self.account_id:
            return self.env["sale.order.line"]
        return self.env["sale.order.line"].search(
            [
                ("order_id.project_account_id", "=", self.account_id.id),
                ("order_id.state", "not in", ["cancel", "draft"]),
            ]
        )

    def action_open_sale_order_lines(self):
        self.ensure_one()
        sale_order_lines = self._get_sale_order_lines()
        action = {
            "type": "ir.actions.act_window",
            "name": _("%(name)s's Sale Order Lines", name=self.name),
            "res_model": "sale.order.line",
            "domain": [("id", "in", sale_order_lines.ids)],
            "context": {
                "create": False,
                "show_sale": True,
                "default_partner_id": self.partner_id.id,
            },
        }

        if len(sale_order_lines) == 1:
            action.update(
                {
                    "res_id": sale_order_lines.id,
                    "view_mode": "form",
                    "views": [(False, "form")],
                }
            )
        else:
            action.update(
                {
                    "view_mode": "list,form",
                    "views": [(False, "list"), (False, "form")],
                }
            )
        return action

    @api.depends("account_id")
    def _compute_sale_order_line_count(self):
        for project in self:
            project.sale_order_line_count = len(project._get_sale_order_lines())
