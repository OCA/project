# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).


def migrate(cr, version):
    """Drop the stale XML IDs of the access rights.

    ``ir.model.access`` is replaced by ``ir.access`` in Odoo 20. The same XML IDs are
    used for the new records, so loading them fails if the old ones are still there.
    """
    if not version:
        return
    cr.execute(
        """
        DELETE FROM ir_model_data
        WHERE module = 'project_type' AND model = 'ir.model.access'
        """
    )
