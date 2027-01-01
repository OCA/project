# Copyright 2017 ForgeFlow S.L.
# Copyright 2017 Luxim d.o.o.
# Copyright 2017 Matmoz d.o.o.
# Copyright 2017 Deneroteam.
# Copyright 2017 Serpent Consulting Services Pvt. Ltd.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).

from odoo import api, fields, models


class Project(models.Model):
    _inherit = "project.project"
    _order = "complete_wbs_code"

    analytic_account_id = fields.Many2one(
        "account.analytic.account",
        "WBS Analytic Account",
        related="account_id",
        readonly=False,
        store=True,
    )

    def _get_project_analytic_wbs(self):
        result = {}
        self.env.cr.execute(
            """
            WITH RECURSIVE children AS (
            SELECT p.id as ppid, p.id as pid, a.id, a.parent_id
            FROM account_analytic_account a
            INNER JOIN project_project p
            ON a.id = p.analytic_account_id
            WHERE p.id IN %s
            UNION ALL
            SELECT b.ppid as ppid, p.id as pid, a.id, a.parent_id
            FROM account_analytic_account a
            INNER JOIN project_project p
            ON a.id = p.analytic_account_id
            JOIN children b ON(a.parent_id = b.id)
            )
            SELECT * FROM children order by ppid
        """,
            (tuple(self.ids),),
        )
        res = self.env.cr.fetchall()
        for r in res:
            if r[0] in result:
                result[r[0]][r[1]] = r[2]
            else:
                result[r[0]] = {r[1]: r[2]}

        return result

    def _get_project_wbs(self):
        result = []
        projects_data = self._get_project_analytic_wbs()
        for ppid in projects_data.values():
            result.extend(ppid.keys())
        return result

    @api.depends(
        "name",
        "analytic_account_id.code",
        "analytic_account_id.parent_id.name",
        "analytic_account_id.parent_id.code",
    )
    def _compute_display_name(self):
        res = super()._compute_display_name()
        for project_item in self:
            data = [project_item.name or ""]
            acc = project_item.analytic_account_id.parent_id
            while acc:
                data.insert(0, acc.name or "")
                acc = acc.parent_id
            data = "/".join(data)
            res2 = project_item.code_get()
            if res2 and res2[0][1]:
                data = "[" + res2[0][1] + "] " + data
            project_item.display_name = data
        return res

    def code_get(self):
        res = []
        for project_item in self:
            data = []
            proj = project_item

            if proj.analytic_account_id.code:
                data.insert(0, proj.analytic_account_id.code)
            else:
                data.insert(0, "")  # pragma: no cover
            acc = proj.analytic_account_id.parent_id
            while acc:
                if acc.code:
                    data.insert(0, acc.code)
                else:
                    data.insert(0, "")  # pragma: no cover

                acc = acc.parent_id

            data = "/".join(data)
            res.append((project_item.id, data))
        return res

    @api.depends("analytic_account_id.parent_id")
    def _compute_child(self):
        for project_item in self:
            child_ids = False
            if project_item.analytic_account_id:
                child_ids = self.env["project.project"].search(
                    [
                        (
                            "analytic_account_id.parent_id",
                            "=",
                            project_item.analytic_account_id.id,
                        )
                    ]
                )
            project_item.project_child_complete_ids = child_ids

    @api.depends("project_child_complete_ids")
    def _compute_has_child(self):
        for project_item in self:
            project_item.has_project_child_complete_ids = (
                len(project_item.project_child_complete_ids.ids) > 0
            )

    def _resolve_analytic_account_id_from_context(self):
        """
        Returns ID of parent analytic account based on the value of
        'default_wbs_parent_id'
        context key, or None if it cannot be resolved to a single
        account.analytic.account
        """
        context = self.env.context or {}

        if isinstance(context.get("default_wbs_parent_id"), int):
            return context["default_wbs_parent_id"]
        if isinstance(context.get("default_parent_id"), int):
            return context["default_parent_id"]
        return None

    def prepare_analytics_vals(self, vals):
        project_plan, _other_plans = self.env["account.analytic.plan"]._get_all_plans()
        analytic_vals = {
            "name": vals.get("name", self.env._("Unknown Analytic Account")),
            "company_id": vals.get("company_id", False),
            "partner_id": vals.get("partner_id"),
            "plan_id": project_plan.id,
            "active": True,
        }
        code = vals.get("code", False)
        if code:
            analytic_vals.update({"code": code})
        return analytic_vals

    def update_project_from_analytic_vals(self, vals):
        new_vals = vals
        if "wbs_parent_id" in vals and not vals["wbs_parent_id"]:
            # it means it comes from a form
            parent = self.env["account.analytic.account"].browse(
                self.env.context.get("default_wbs_parent_id")
                or self.env.context.get("default_parent_id", False)
            )
            if parent:
                account_analytic = self.env["account.analytic.account"].browse(
                    vals.get("analytic_account_id", False)
                )
                new_vals.update(
                    {
                        "wbs_parent_id": parent.id,
                        "code": account_analytic.code,
                        "project_analytic_id": parent.project_analytic_id.id,
                        "account_class": parent.account_class,
                    }
                )
        return new_vals

    wbs_parent_id = fields.Many2one(
        related="analytic_account_id.parent_id",
        readonly=False,
    )
    wbs_child_ids = fields.One2many(
        related="analytic_account_id.child_ids",
        readonly=False,
    )
    project_child_complete_ids = fields.Many2many(
        comodel_name="project.project",
        string="Project Hierarchy",
        compute="_compute_child",
    )
    has_project_child_complete_ids = fields.Boolean(
        compute="_compute_has_child",
    )
    wbs_indent = fields.Char(
        related="analytic_account_id.wbs_indent",
    )
    complete_wbs_code = fields.Char(
        related="analytic_account_id.complete_wbs_code",
        string="WBS Code",
        store=True,
    )
    code = fields.Char(
        related="analytic_account_id.code",
        readonly=False,
    )
    complete_wbs_name = fields.Char(
        related="analytic_account_id.complete_wbs_name",
    )
    project_analytic_id = fields.Many2one(
        related="analytic_account_id.project_analytic_id", readonly=True, store=True
    )
    account_class = fields.Selection(
        related="analytic_account_id.account_class",
        store=True,
        default="project",
        readonly=False,
    )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            analytic_vals = self.prepare_analytics_vals(vals)
            # The form sends account_id: False to users with the analytic group
            if not vals.get("analytic_account_id") and not vals.get("account_id"):
                aa = self.env["account.analytic.account"].create(analytic_vals)
                vals.pop("account_id", None)
                vals.update({"analytic_account_id": aa.id})
                if not vals.get("code"):
                    vals.update({"code": aa.code})
                self.update_project_from_analytic_vals(vals)
        return super().create(vals_list)

    @api.model
    def action_open_child_view(self, act_window):
        """
        :return dict: dictionary value for created view
        """
        res = self.env["ir.actions.act_window"]._for_xml_id(act_window)
        domain = []
        project_ids = []
        child_project_ids = self.env["project.project"].search(
            [("analytic_account_id.parent_id", "=", self.analytic_account_id.id)]
        )
        for child_project_id in child_project_ids:
            project_ids.append(child_project_id.id)
        res["context"] = {
            "default_wbs_parent_id": (
                self.analytic_account_id and self.analytic_account_id.id or False
            ),
            "default_partner_id": (self.partner_id and self.partner_id.id or False),
            "default_user_id": (self.user_id and self.user_id.id or False),
        }
        domain.append(("id", "in", project_ids))
        res.update({"display_name": self.name, "domain": domain, "nodestroy": False})
        return res

    def action_open_child_tree_view(self):
        self.ensure_one()
        return self.action_open_child_view("project_wbs.open_view_project_wbs")

    def action_open_child_kanban_view(self):
        self.ensure_one()
        return self.action_open_child_view("project_wbs.open_view_wbs_kanban")

    def action_open_parent_tree_view(self):
        """
        :return dict: dictionary value for created view
        """
        self.ensure_one()
        domain = []
        analytic_account_ids = []
        res = self.env["ir.actions.act_window"]._for_xml_id(
            "project_wbs.open_view_project_wbs"
        )
        if self.analytic_account_id.parent_id:
            for parent_project_id in self.env["project.project"].search(
                [("analytic_account_id", "=", self.analytic_account_id.parent_id.id)]
            ):
                analytic_account_ids.append(parent_project_id.id)
        domain.append(("id", "in", analytic_account_ids))
        res.update({"display_name": self.name, "domain": domain, "nodestroy": False})
        return res

    def write(self, vals):
        res = super().write(vals)
        if "wbs_parent_id" in vals:
            for account in self.env["account.analytic.account"].browse(
                self.analytic_account_id.get_child_accounts().keys()
            ):
                account._compute_complete_wbs_code()
                account._compute_complete_wbs_name()
        if "active" in vals and vals["active"]:
            for project in self.filtered(lambda p: not p.analytic_account_id.active):
                project.analytic_account_id.active = True
        if "user_id" in vals:
            for account in self.env["account.analytic.account"].browse(
                self.analytic_account_id.get_child_accounts().keys()
            ):
                account.user_id = vals["user_id"]
        return res

    def action_open_parent_kanban_view(self):
        """
        :return dict: dictionary value for created view
        """
        self.ensure_one()
        domain = []
        analytic_account_ids = []
        res = self.env["ir.actions.act_window"]._for_xml_id(
            "project_wbs.open_view_wbs_kanban"
        )
        if self.analytic_account_id.parent_id:
            for parent_project_id in self.env["project.project"].search(
                [("analytic_account_id", "=", self.analytic_account_id.parent_id.id)]
            ):
                analytic_account_ids.append(parent_project_id.id)
        domain.append(("id", "in", analytic_account_ids))
        res.update({"display_name": self.name, "domain": domain, "nodestroy": False})
        return res

    @api.onchange("wbs_parent_id")
    def on_change_parent(self):
        self.analytic_account_id._onchange_parent_id()

    def action_open_view_project_form(self):
        view = {
            "name": self.env._("Details"),
            "view_mode": "form,list,kanban",
            "res_model": "project.project",
            "view_id": False,
            "type": "ir.actions.act_window",
            "target": "current",
            "res_id": self.id,
            "context": self.env.context,
        }
        return view
