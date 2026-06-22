from odoo import models, fields
from odoo.addons.sale.models.sale_order import SaleOrder as OdooSaleOrder


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    sale_description = fields.Char(string='Sale Description')

    #
    # def _unlink_except_draft_or_cancel(self):
    #     # You can log, modify, or extend logic here if needed
    #     return super(SaleOrder, self)._unlink_except_draft_or_cancel()


# This Method is an alternative of the above commented code
def custom_unlink_except_draft_or_cancel(self):
    # Optional: custom logic
    return super(OdooSaleOrder, self)._unlink_except_draft_or_cancel()


# Now we are able to delete a sent quotation or a confirmed sales order which was not
# allowed previously and displayed an error message upon triggerring delete action


OdooSaleOrder._unlink_except_draft_or_cancel = custom_unlink_except_draft_or_cancel

# def _unlink_except_draft_or_cancel(self):
#     for order in self:
#         if order.state not in ('draft', 'cancel'):
#             raise UserError(_(
#                 "You can not delete a sent quotation or a confirmed sales order."
#                " You must first cancel it."))

# The above is my original function defined inside sale/sale_order.py file
# it prevents the deletion of a confirmed quotation i.e. the one not in draft or cancel state
# but i will inherit it and prevent the code to reach this point of the code:
# if order.state not in ('draft', 'cancel'):
#             raise UserError(_(
#                 "You can not delete a sent quotation or a confirmed sales order."
#                " You must first cancel it."))
# Thus, we first need to import
# from odoo.addons.sale.models.sale_order import SaleOrder as OdooSaleOrder
# NOTE :
# The original topic was : How t Inherit / Override a Super Function , i.e. already
# inherited function but, I have observed that it was orginally not a super function
# defined inside sale/sale_order.py file
