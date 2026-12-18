from odoo import models


class ProjectProject(models.Model):
    _inherit = "project.project"

    def _check_dashboard_access(self):
        self.ensure_one()
        self.check_access("read")
        return self.env.user.has_group("project.group_project_user")

    def action_profitability_items(self, section_name, domain=None, res_id=False):
        return {}

    def get_panel_data(self):
        self.ensure_one()
        if not self._check_dashboard_access():
            return {}
        show_profitability = self._show_profitability()
        panel_data = {
            "currency_id": self.currency_id.id,
            "show_project_profitability_helper": show_profitability
            and self._show_profitability_helper(),
            "show_milestones": self.allow_milestones,
        }
        if self.allow_milestones:
            panel_data["milestones"] = self._get_milestones()
        if show_profitability:
            profitability_items = self.with_context(
                active_test=False
            )._get_profitability_items()
            if (
                self._get_profitability_sequence_per_invoice_type()
                and profitability_items
                and "revenues" in profitability_items
                and "costs" in profitability_items
            ):  # sort the data values
                profitability_items["revenues"]["data"] = sorted(
                    profitability_items["revenues"]["data"], key=lambda k: k["sequence"]
                )
                profitability_items["costs"]["data"] = sorted(
                    profitability_items["costs"]["data"], key=lambda k: k["sequence"]
                )
            panel_data["profitability_items"] = profitability_items
            panel_data["profitability_labels"] = self._get_profitability_labels()
        return panel_data

    def _get_profitability_labels(self):
        return {}

    def _get_profitability_sequence_per_invoice_type(self):
        return {}

    def _get_already_included_profitability_invoice_line_ids(self):
        # To be extended to avoid account.move.line overlap between
        # profitability reports.
        return []

    def _show_profitability(self):
        self.ensure_one()
        return True

    def _show_profitability_helper(self):
        return self.env.user.has_group("analytic.group_analytic_accounting")

    def _get_profitability_aal_domain(self):
        return [("account_id", "in", self.account_id.ids)]

    def _get_profitability_items(self, with_action=True):
        return self._get_items_from_aal(with_action)

    def _get_items_from_aal(self, with_action=True):
        return {
            "revenues": {"data": [], "total": {"invoiced": 0.0, "to_invoice": 0.0}},
            "costs": {"data": [], "total": {"billed": 0.0, "to_bill": 0.0}},
        }

    def _get_milestones(self):
        self.ensure_one()
        return {
            "data": self.milestone_ids._get_data_list(),
        }
