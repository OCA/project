# Part of Odoo. See LICENSE file for full copyright and licensing details.
# Copyright 2026 Tecnativa
{
    "name": "Project Dashboard",
    "summary": "Dashboard with more useful project information",
    "version": "20.0.1.0.0",
    "category": "Project Management",
    "website": "https://github.com/OCA/project",
    "author": "Odoo, Tecnativa, Odoo Community Association (OCA)",
    "license": "LGPL-3",
    "application": False,
    "installable": True,
    "depends": ["project"],
    "data": ["views/project_views.xml"],
    "assets": {
        "web.assets_backend": [
            "project_dashboard/static/src/**/*",
        ]
    },
}
