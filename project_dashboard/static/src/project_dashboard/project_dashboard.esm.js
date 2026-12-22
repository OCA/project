import {Component, useProps} from "@odoo/owl";
import {ProjectRightSidePanel} from "./project_right_side_panel.esm";
import {registry} from "@web/core/registry";
import {standardWidgetProps} from "@web/views/widgets/standard_widget_props";

export class ProjectDashboardWidget extends Component {
    static template = "project_dashboard.ProjectDashboard";
    static components = {ProjectRightSidePanel};

    props = useProps(standardWidgetProps);

    get context() {
        return {
            ...this.props.record.context,
            active_id: this.props.record.resId,
            active_model: "project.project",
            default_project_id: this.props.record.resId,
        };
    }
}

registry.category("view_widgets").add("project_dashboard", {
    component: ProjectDashboardWidget,
});
