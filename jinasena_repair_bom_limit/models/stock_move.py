# -*- coding: utf-8 -*-

from odoo import api, models
from odoo.exceptions import ValidationError


class StockMove(models.Model):
    _inherit = 'stock.move'

    @api.constrains('product_id', 'repair_id', 'repair_line_type')
    def _check_product_in_bom(self):
        """Ensure repair parts are in the product's BoM."""
        for move in self:
            if not move.repair_id or move.repair_line_type != 'add':
                continue

            if not move.repair_id.product_id or not move.product_id:
                continue

            allowed_products = move.repair_id.allowed_product_ids

            if not allowed_products:
                raise ValidationError(
                    f"Cannot add repair part: The product '{move.repair_id.product_id.display_name}' "
                    f"has no Bill of Materials defined. Please define a BoM before adding repair parts."
                )

            if move.product_id not in allowed_products:
                allowed_names = ', '.join(allowed_products.mapped('display_name')[:5])
                if len(allowed_products) > 5:
                    allowed_names += f', ... ({len(allowed_products)} total)'

                raise ValidationError(
                    f"Invalid product for repair part!\n\n"
                    f"Product '{move.product_id.display_name}' is not a component in the "
                    f"Bill of Materials of '{move.repair_id.product_id.display_name}'.\n\n"
                    f"Allowed components: {allowed_names}"
                )

    @api.onchange('product_id')
    def _onchange_product_id_check_bom(self):
        """Onchange disabled - domain filter handles UI restriction."""
        pass
