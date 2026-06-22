from odoo import models, fields, api, _


class PatientTag(models.Model):
    _name = "patient.tag"
    _description = "Patient tag"

    name = fields.Char(string="Name", required=True, trim=False)
    # if I do not need to copy active upon clicking duplicate
    # then copy=False
    active = fields.Boolean(string="Active", default=True, copy=False)
    # for widget = "color_picker"
    color = fields.Integer(string="Color")
    # for widget = "color"
    color_2 = fields.Char(string="Color_2")
    sequence = fields.Integer(string="Sequence")

    # sql_constraints in odoo
    _sql_constraints = [('unique_tag_name', 'unique(name,active)', 'Name must be unique'),
                        ('check_sequence', 'check(sequence>0)', 'Sequence must be non zero positive number')]

    # Overriding copy Function in odoo
    @api.returns('self', lambda value: value.id)
    def copy(self, default=None):
        if default is None:
            default = {}
        if not default.get('name'):
            # default['name'] = self.name + "(Copy)"
            # The above and below lines will work as same , above is easy to understand
            # below is standardized way
            default['name'] = _('%s (Copy)') % self.name
            default['sequence'] = 10

        return super(PatientTag, self).copy(default)
