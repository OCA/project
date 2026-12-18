# Copyright 2026 glueckkanja AG
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl-3.0)

from odoo import api, fields, models


class ProductTemplate(models.Model):
    _inherit = "product.template"

    reuse_project = fields.Boolean(
        help="Sales orders containing this product reuse the project configured "
        "on the customer.",
    )
    reuse_project_visible = fields.Boolean(
        compute="_compute_reuse_project_visible",
        export_string_translation=False,
    )

    @api.model
    def _get_reuse_project_service_trackings(self):
        """Values of *Create on Order* creating tasks in the project of the order.

        ``copy_tasks_in_project`` is the value added by ``sale_project_copy_tasks``,
        which is no dependency of this module: it is ignored when that module is
        not installed. Extend this method to support other values.
        """
        return ["task_in_project", "project_only", "copy_tasks_in_project"]

    @api.depends("service_tracking")
    def _compute_reuse_project_visible(self):
        service_trackings = self._get_reuse_project_service_trackings()
        for product in self:
            product.reuse_project_visible = (
                product.service_tracking in service_trackings
            )

    @api.onchange("service_tracking")
    def _onchange_service_tracking_reuse_project(self):
        """Clear the flag when it does not apply, like core does for projects."""
        if not self.reuse_project_visible:
            self.reuse_project = False
