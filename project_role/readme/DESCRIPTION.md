This module allows maintaining project roster based on roles and
assignments. List of roles is configured at company level, while
assignments can be created on project, company, and cross-company
levels, with configurable inheritance.

Since Odoo 19.0, *Project Roles* (`project.role`) is a native model of the
`project` module, used to assign people to the tasks of a project template.
This module extends the native roles with a hierarchy of roles, a description
and a company, and adds the project, company and cross-company assignments.
