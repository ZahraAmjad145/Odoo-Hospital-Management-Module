from odoo import models, fields, api


# ADDING A NEW FIELD TO SALE REPORT MODEL IN ODOO
# IT IS NOT A NORMAL VIEW RATHER A DATABASE VIEW CREATED USING A QUERY
class SaleReport(models.Model):
    _inherit = 'sale.report'

    confirmed_user_id = fields.Many2one('res.users', string='Confirmed User', readonly=True)

    # At this stage Confirmed User will be added to the view, but it will be visible in
    # Add Custom Group , selecting it and clicking apply will give an error because :
    # Currently, the field does not exist by grouping by that field because currently the system
    # does not know from where and how to get value for than field

    # But now error will be disappeared :
    def _select_additional_fields(self):
        res = super()._select_additional_fields()
        res['confirmed_user_id'] = "s.confirmed_user_id"
        return res

# This depends upon how query is written , in our case we already had an existing sample
# in addons-->sale_margin-->report/sale_report.py
