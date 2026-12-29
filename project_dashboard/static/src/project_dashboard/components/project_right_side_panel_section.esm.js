import {Component, t, useProps} from "@odoo/owl";
import {useService} from "@web/core/utils/hooks";

export class ProjectRightSidePanelSection extends Component {
    static template = "project_dashboard.ProjectRightSidePanelSection";
    props = useProps({
        name: t.string().optional(),
        header: t.boolean().optional(true),
        show: t.boolean(),
        showData: t.boolean().optional(true),
        slots: t.object({
            default: t.any(),
            header: t.any().optional(),
            title: t.any().optional(),
        }),
        dataClassName: t.string().optional(),
        headerClassName: t.string().optional(),
    });

    setup() {
        this.ui = useService("ui");
    }
}
