Odoo hides subtasks in the project task lists because the list actions filter
on `display_in_project = True`.

This module overrides the domain of the main task list actions
(`project.action_view_all_task`, `project.action_view_task` and
`project.act_project_project_2_project_task_all`) so subtasks are listed too.
