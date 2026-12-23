# Copyright 2026 INVITU (<https://www.invitu.com>)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import models
from odoo.osv import expression
from odoo.tools.misc import unquote


class ProjectTask(models.Model):
    _inherit = "project.task"

    def _domain_sale_line_id(self):
        domain = super()._domain_sale_line_id()
        domain = expression.AND(
            [domain, [("order_id", "=?", unquote("project_sale_order_id"))]]
        )
        return domain
