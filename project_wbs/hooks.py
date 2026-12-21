import logging

logger = logging.getLogger(__name__)


def pre_init_hook(env):
    # avoid crashing installation because of having same complete_wbs_code
    for aa in (
        env["account.analytic.account"]
        .with_context(active_test=False)
        .search([("code", "=", False)])
    ):
        aa._write(
            {"code": env["ir.sequence"].next_by_code("account.analytic.account.code")}
        )
    logger.info("Assigning default code to existing analytic accounts")

    # The analytic account of a project is core's account_id from 18.0
    projects = (
        env["project.project"]
        .with_context(active_test=False)
        .search([("account_id", "=", False)])
    )
    projects._create_analytic_account()
    projects.filtered(lambda p: not p.active).mapped("account_id").write(
        {"active": False}
    )
