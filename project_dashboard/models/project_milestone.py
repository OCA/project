# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import models


class ProjectMilestone(models.Model):
    _inherit = "project.milestone"

    def toggle_is_reached(self, is_reached):
        self.ensure_one()
        self.update({"is_reached": is_reached})
        return self._get_data()
