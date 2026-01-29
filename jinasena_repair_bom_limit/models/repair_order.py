# -*- coding: utf-8 -*-

from odoo import api, fields, models


class RepairOrder(models.Model):
    _inherit = 'repair.order'

    allowed_product_ids = fields.Many2many(
        'product.product',
        compute='_compute_allowed_product_ids',
        string='Allowed Products',
        help='Products that can be added to repair lines based on BoM'
    )

    @api.depends('product_id', 'product_id.product_tmpl_id.bom_ids')
    def _compute_allowed_product_ids(self):
        """Compute allowed products from the product's BoM, including nested components."""
        for repair in self:
            if not repair.product_id:
                repair.allowed_product_ids = [(5, 0, 0)]
                continue

            bom_dict = self.env['mrp.bom']._bom_find(
                repair.product_id,
                company_id=repair.company_id.id,
                bom_type='normal'
            )
            bom = bom_dict.get(repair.product_id, self.env['mrp.bom'])

            if not bom:
                repair.allowed_product_ids = [(5, 0, 0)]
                continue

            allowed_products = self._get_bom_components(bom)
            repair.allowed_product_ids = [(6, 0, allowed_products.ids)]

    def _get_bom_components(self, bom):
        """Flatten BoM structure to get all components including nested ones."""
        products = self.env['product.product']

        for line in bom.bom_line_ids:
            products |= line.product_id

            sub_bom_dict = self.env['mrp.bom']._bom_find(
                line.product_id,
                company_id=bom.company_id.id,
                bom_type='normal'
            )
            sub_bom = sub_bom_dict.get(line.product_id, self.env['mrp.bom'])

            if sub_bom:
                products |= self._get_bom_components(sub_bom)

        return products

    @api.onchange('product_id')
    def _onchange_product_id_bom_warning(self):
        """Warn user if selected product has no BoM."""
        if self.product_id:
            bom_dict = self.env['mrp.bom']._bom_find(
                self.product_id,
                company_id=self.company_id.id,
                bom_type='normal'
            )
            bom = bom_dict.get(self.product_id, self.env['mrp.bom'])
            if not bom:
                return {
                    'warning': {
                        'title': 'No Bill of Materials',
                        'message': 'The selected product has no Bill of Materials defined. '
                                   'You will not be able to add any repair parts.'
                    }
                }
