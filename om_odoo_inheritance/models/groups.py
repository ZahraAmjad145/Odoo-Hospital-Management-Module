from odoo import models, fields, api
import logging

_logger = logging.getLogger(__name__)


class ResGroups(models.Model):
    _inherit = "res.groups"

    # I need to hide Use Task Dependencies user group
    # thus in debug mode after opening that user group , click on debug icon , then select view
    # metadata and copy its XML id
    # There is a function which is responsible to render user groups in
    # Settings > Users & Companies > Groups (when loading under a specific module/app)
    # In short to hide user groups inherit a get_application_groups Function and just add a new domain
    # to exclude particular user group

    def get_application_groups(self, domain):
        group_id = self.env.ref('project.group_project_task_dependencies').id
        stage_group_id = self.env.ref('project.group_project_stages').id
        return super(ResGroups, self).get_application_groups(domain + [('id', 'not in', (group_id, stage_group_id))])
