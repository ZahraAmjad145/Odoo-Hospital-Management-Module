from odoo import models, fields, api
import logging

_logger = logging.getLogger(__name__)


class StockMove(models.Model):
    _inherit = 'stock.move'

    quantity = fields.Float(string='On Hand', compute='_compute_quantity', store=True)

    @api.depends('product_id', 'picking_id.location_id')
    def _compute_quantity(self):
        for record in self:
            record.quantity = 0.0
            product = record.product_id
            location = record.picking_id.location_id

            if product and location:
                quants = self.env['stock.quant'].search([
                    ('product_id', '=', product.id),
                    ('location_id', '=', location.id)
                ])
                # Sum up the quantity from all quants
                total_qty = sum(quants.mapped('quantity'))
                _logger.info(f"Product: {product.display_name}, Location: {location.complete_name}, Qty: {total_qty}")
                record.quantity = total_qty