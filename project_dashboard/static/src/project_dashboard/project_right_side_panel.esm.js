import {Component, onWillStart, proxy, t, useProps} from "@odoo/owl";
import {ProjectMilestone} from "./components/project_milestone.esm";
import {ProjectProfitability} from "./components/project_profitability.esm";
import {ProjectRightSidePanelSection} from "./components/project_right_side_panel_section.esm";
import {formatFloat} from "@web/views/fields/formatters";
import {getCurrency} from "@web/core/currency";
import {useService} from "@web/core/utils/hooks";
export class ProjectRightSidePanel extends Component {
    static components = {
        ProjectRightSidePanelSection,
        ProjectMilestone,
        ProjectProfitability,
    };
    static template = "project_dashboard.ProjectRightSidePanel";
    props = useProps({
        context: t.object(),
    });

    setup() {
        this.orm = useService("orm");
        this.actionService = useService("action");
        this.state = proxy({
            data: {
                milestones: {
                    data: [],
                },
                profitability_items: {
                    costs: {data: [], total: {billed: 0.0, to_bill: 0.0}},
                    revenues: {data: [], total: {invoiced: 0.0, to_invoice: 0.0}},
                },
                currency_id: false,
            },
        });

        onWillStart(() => this.loadData());
    }

    get panelVisible() {
        return (
            this.state.data.show_milestones ||
            this.state.data.show_project_profitability_helper
        );
    }

    get context() {
        return this.props.context;
    }

    get projectId() {
        return this.context.active_id;
    }

    get currencyId() {
        return this.state.data.currency_id;
    }

    get showProjectProfitability() {
        const {costs, revenues} = this.state.data.profitability_items;
        return costs.data.length || revenues.data.length;
    }

    formatMonetary(value, options = {}) {
        const valueFormatted = formatFloat(value, {
            ...options,
            digits: [false, 0],
            noSymbol: true,
        });
        const currency = getCurrency(this.currencyId);
        if (!currency) {
            return valueFormatted;
        }
        if (currency.position === "after") {
            return `${valueFormatted}\u00A0${currency.symbol}`;
        }
        return `${currency.symbol}\u00A0${valueFormatted}`;
    }

    async loadData() {
        if (!this.projectId) {
            return {};
        }
        const data = await this.orm.call(
            "project.project",
            "get_panel_data",
            [[this.projectId]],
            {context: this.context}
        );
        this.state.data = data;
        return data;
    }

    async viewMilestones() {
        this.actionService.doActionButton({
            type: "object",
            resId: this.projectId,
            name: "action_get_list_view",
            resModel: "project.project",
        });
    }

    async onProjectActionClick(params) {
        this.actionService.doActionButton({
            type: "action",
            resId: this.projectId,
            context: this.context,
            resModel: "project.project",
            ...params,
        });
    }
}
