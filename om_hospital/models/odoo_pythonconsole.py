from odoo import api, fields, models
from odoo.tools.safe_eval import safe_eval
import logging

_logger = logging.getLogger(__name__)


class OdooPythonConsole(models.Model):
    _name = "odoo.pythonconsole"
    _description = "Odoo PythonConsole"

    DEFAULT_ENV_VARIABLES = """# Available variables:
#  - self: Current Object
#  - self.env: Odoo Environment on which the action is triggered
#  - self.env.user: Return the current user (as an instance)
#  - self.env.is_system: Return whether the current user has group "Settings", or is in superuser mode.
#  - self.env.is_admin: Return whether the current user has group "Access Rights", or is in superuser mode.
#  - self.env.is_superuser: Return whether the environment is in superuser mode.
#  - self.env.company: Return the current company (as an instance)
#  - self.env.companies: Return a recordset of the enabled companies by the user
#  - self.env.lang: Return the current language code
"""

    model_id = fields.Many2one('ir.model', string='Model')
    help_text = fields.Text(string='Help', default=DEFAULT_ENV_VARIABLES, readonly=True)
    code = fields.Text(string='Code')
    result = fields.Text(string='Result')

    def action_execute(self):
        try:
            if self.model_id:
                model = self.env[self.model_id.model]
            else:
                model = self
            self.result = str(safe_eval(self.code.strip(), {'self': model}))
        except Exception as e:
            self.result = str(e)

    def action_clear(self):
        self.code = ""
        self.result = ""
