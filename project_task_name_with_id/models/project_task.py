# Copyright 2023 Quartile (https://www.quartile.co)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import api, models
from odoo.fields import Domain


class ProjectTask(models.Model):
    _inherit = "project.task"

    @api.depends("name")
    def _compute_display_name(self):
        res = super()._compute_display_name()
        for task in self:
            if not task.id:
                continue
            task.display_name = f"[{task.id}] {task.display_name}"
        return res

    @api.model
    def name_search(self, name="", domain=None, operator="ilike", limit=100):
        search_domain = Domain.AND(
            [
                domain or [],
                ["|", ("name", operator, name), ("id", operator, name)],
            ]
        )
        records = self.search(search_domain, limit=limit)
        return [(rec.id, rec.display_name or "") for rec in records]
