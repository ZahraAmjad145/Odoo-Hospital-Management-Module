from odoo import models, fields, api
import logging

_logger = logging.getLogger(__name__)


class SaleOrder(models.Model):
    _inherit = "sale.order"
    # adding a field in inherited model is same as adding one in simple model
    confirmed_user_id = fields.Many2one('res.users', string="Confirmed User")

    # since we need to inherit a model we will use _inherit ="name of the model that needs to be inherited"
    # _name attribute is used when we define a new model but here we need to inherit an existing mode
    # therefore using keyword _inherit
    # in order to add this newly added field in the view of sale.order module we have to inherit the
    # corresponding view

    # syntax of inheriting a function
    # def function_name(self):
    #     super(ClassName , self).function_name

    # if we do not specify super , original function will not get executed i.e. state
    # will not change upon clicking the confirm button
    # self.env.user.id will give us current logged-in user i.e. current user's id
    def action_confirm(self):
        _logger.info('Success')
        super(SaleOrder, self).action_confirm()
        self.confirmed_user_id = self.env.user.id

    # the purpose is to pass the field value i.e. the value of confirmed_user_id (from quotations)
    # form to so_confirmed_user_id in invoice form upon generating invoice , for this we have to trace
    # how the invoice is getting generated,In debug mode placing the cursor on Create Invoice Button
    # we get to know that create invoice method is being executed , tracing that method in code
    # we found another method prepare_invoice responsible for generation of invoice , thus we will override
    # if it were character field we have to pass .name but both are same model so passed .id
    # that function
    def _prepare_invoice(self):
        invoice_vals = super(SaleOrder, self)._prepare_invoice()
        invoice_vals['so_confirmed_user_id'] = self.confirmed_user_id.id
        return invoice_vals
