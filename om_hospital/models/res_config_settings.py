from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    cancel_days = fields.Integer(string='Cancel Days', config_parameter='om_hospital.cancel_day')
    # observe that it is a transient model and transient model will not store data in database
    # config_parameter is the shortcut introduced by odoo .Once you specify it inside res.config.settings
    # for a field , it will create a record entry inside ir.config_parameter table with key
    # config_parameter which is om_hospital for above case
