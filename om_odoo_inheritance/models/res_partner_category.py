from odoo import models, fields, api


class PartnerCategory(models.Model):
    _name = 'res.partner.category'
    # to inherit more than one model , write in the form of list i.e. inside []
    _inherit = ['res.partner.category', 'mail.thread']
    # mail.thread is responsible to bring the tracking fields

    # # These are the originally existing fields in res_partner.py file
    # name = fields.Char('Name', required=True, translate=True)
    # color = fields.Integer(string='Color', default=_get_default_color, aggregator=False)
    # parent_id: PartnerCategory = fields.Many2one('res.partner.category', string='Category', index=True,
    #                                              ondelete='cascade')
    # child_ids: PartnerCategory = fields.One2many('res.partner.category', 'parent_id', string='Child Tags')
    # active = fields.Boolean(default=True, help="The active field allows you to hide the category without removing it.")
    # parent_path = fields.Char(index=True)
    # partner_ids: Partner = fields.Many2many('res.partner', column1='category_id', column2='partner_id',
    #                                         string='Partners', copy=False)
    # To enable tracking we cannot directly add in the original code : tracking =True rather
    # we will do
    name = fields.Char(tracking=True)
    # This will take 'Name', required=True, translate=True from original model and tracking
    # from here

############## NOTE ###########################
# Although we have inherited the form view and added chatter to the existing model using inheritance,
# in this specific case: Contacts → Configuration / Contact Tags only has a list view, not a form view.
# Therefore, we cannot visually see the impact of the chatter.
#
# However, to add chatter functionality, it is mandatory to inherit from 'mail.thread' and 'mail.activity.mixin'
# in the model definition.
#
# Steps to ensure chatter works:
# 1. In the model, inherit from 'mail.thread' and 'mail.activity.mixin'.
# 2. In `_name`, use the original model name (not a new one).
# 3. Import the Python file in `__init__.py`.
# 4. Add the related XML file in `__manifest__.py` under the 'data' section.
# 5. Make sure to add `'mail'` to the `depends` list in `__manifest__.py`.
