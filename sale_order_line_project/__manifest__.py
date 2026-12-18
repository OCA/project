# © 2026 Solvos Consultoría Informática (<http://www.solvos.es>)
# License AGPL-3 - See http://www.gnu.org/licenses/agpl-3.0.html

{
    "name": "Sale Order Line Project",
    "summary": """
        Add a button in Projects form that joins them with the
        sale order lines that have the same analytic account as the project
    """,
    "author": "Solvos, Odoo Community Association (OCA)",
    "license": "AGPL-3",
    "version": "18.0.1.0.0",
    "category": "Project",
    "website": "https://github.com/OCA/project",
    "depends": ["sale_project"],
    "data": [
        "views/project_project.xml",
    ],
    "installable": True,
}
