import {Component, onWillUpdateProps, proxy, t, useProps} from "@odoo/owl";
import {formatDate} from "@web/core/l10n/dates";
import {useService} from "@web/core/utils/hooks";

const {DateTime} = luxon;

export class ProjectMilestone extends Component {
    static template = "project_dashboard.ProjectMilestone";
    props = useProps({
        context: t.object(),
        milestone: t.object(),
    });

    setup() {
        this.orm = useService("orm");
        this.milestone = proxy(this.props.milestone);
        this.state = proxy({
            colorClass: this._getColorClass(),
            checkboxIcon: this._getCheckBoxIcon(),
        });
        onWillUpdateProps(this.onWillUpdateProps);
    }

    get resModel() {
        return "project.milestone";
    }

    get deadline() {
        if (!this.milestone.deadline) return;
        return formatDate(DateTime.fromISO(this.milestone.deadline));
    }

    _getColorClass() {
        return this.milestone.is_deadline_exceeded &&
            !this.milestone.can_be_marked_as_done
            ? "text-danger"
            : this.milestone.can_be_marked_as_done
              ? "text-success"
              : "";
    }

    _getCheckBoxIcon() {
        return this.milestone.is_reached ? "check" : "square";
    }

    onWillUpdateProps(nextProps) {
        if (nextProps.milestone) {
            this.milestone = nextProps.milestone;
            this.state.colorClass = this._getColorClass();
            this.state.checkboxIcon = this._getCheckBoxIcon();
        }
    }

    async toggleIsReached() {
        if (!this.write_mutex) {
            this.write_mutex = true;
            this.milestone = await this.orm.call(this.resModel, "toggle_is_reached", [
                [this.milestone.id],
                !this.milestone.is_reached,
            ]);
            this.state.colorClass = this._getColorClass();
            this.state.checkboxIcon = this._getCheckBoxIcon();
            this.write_mutex = false;
        }
    }
}
