# -*- coding: utf-8 -*-

from odoo.tests.common import TransactionCase
from odoo.exceptions import ValidationError


class TestRepairBomLimit(TransactionCase):

    def setUp(self):
        super(TestRepairBomLimit, self).setUp()

        self.product_final = self.env['product.product'].create({
            'name': 'Final Product (Laptop)',
            'type': 'product',
        })

        self.component_screen = self.env['product.product'].create({
            'name': 'LCD Screen',
            'type': 'product',
        })

        self.component_battery = self.env['product.product'].create({
            'name': 'Battery',
            'type': 'product',
        })

        self.component_motherboard = self.env['product.product'].create({
            'name': 'Motherboard',
            'type': 'product',
        })

        self.subcomponent_cpu = self.env['product.product'].create({
            'name': 'CPU Chip',
            'type': 'product',
        })

        self.subcomponent_ram = self.env['product.product'].create({
            'name': 'RAM Module',
            'type': 'product',
        })

        self.product_other = self.env['product.product'].create({
            'name': 'Random Part (Not in BoM)',
            'type': 'product',
        })

        self.bom_motherboard = self.env['mrp.bom'].create({
            'product_tmpl_id': self.component_motherboard.product_tmpl_id.id,
            'product_qty': 1.0,
            'type': 'normal',
            'bom_line_ids': [
                (0, 0, {
                    'product_id': self.subcomponent_cpu.id,
                    'product_qty': 1.0,
                }),
                (0, 0, {
                    'product_id': self.subcomponent_ram.id,
                    'product_qty': 2.0,
                }),
            ]
        })

        self.bom_final = self.env['mrp.bom'].create({
            'product_tmpl_id': self.product_final.product_tmpl_id.id,
            'product_qty': 1.0,
            'type': 'normal',
            'bom_line_ids': [
                (0, 0, {
                    'product_id': self.component_screen.id,
                    'product_qty': 1.0,
                }),
                (0, 0, {
                    'product_id': self.component_battery.id,
                    'product_qty': 1.0,
                }),
                (0, 0, {
                    'product_id': self.component_motherboard.id,
                    'product_qty': 1.0,
                }),
            ]
        })

        # Product without BoM
        self.product_no_bom = self.env['product.product'].create({
            'name': 'Product Without BoM',
            'type': 'product',
        })

    def test_01_allowed_products_computed(self):
        """Test allowed products computation from BoM"""
        repair = self.env['repair.order'].create({
            'product_id': self.product_final.id,
        })

        self.assertIn(self.component_screen, repair.allowed_product_ids,
                      "Screen should be in allowed products")
        self.assertIn(self.component_battery, repair.allowed_product_ids,
                      "Battery should be in allowed products")
        self.assertIn(self.component_motherboard, repair.allowed_product_ids,
                      "Motherboard should be in allowed products")

    def test_02_multi_level_bom_components(self):
        """Test multi-level BoM flattening"""
        repair = self.env['repair.order'].create({
            'product_id': self.product_final.id,
        })

        self.assertIn(self.subcomponent_cpu, repair.allowed_product_ids,
                      "CPU (sub-component) should be in allowed products")
        self.assertIn(self.subcomponent_ram, repair.allowed_product_ids,
                      "RAM (sub-component) should be in allowed products")

    def test_03_add_valid_component_success(self):
        """Adding valid BoM component should succeed"""
        repair = self.env['repair.order'].create({
            'product_id': self.product_final.id,
        })

        line = self.env['stock.move'].create({
            'name': 'Test Move',
            'repair_id': repair.id,
            'product_id': self.component_screen.id,
            'product_uom_qty': 1.0,
            'product_uom': self.component_screen.uom_id.id,
            'location_id': self.env.ref('stock.stock_location_stock').id,
            'location_dest_id': self.env.ref('stock.stock_location_stock').id,
            'repair_line_type': 'add',
        })

        self.assertTrue(line, "Repair line should be created successfully")
        self.assertEqual(line.product_id, self.component_screen,
                         "Product should be the screen component")

    def test_04_add_valid_subcomponent_success(self):
        """
        Adding valid sub-component should succeed
        """
        repair = self.env['repair.order'].create({
            'product_id': self.product_final.id,
        })

        line = self.env['stock.move'].create({
            'name': 'Test Move',
            'repair_id': repair.id,
            'product_id': self.subcomponent_cpu.id,
            'product_uom_qty': 1.0,
            'product_uom': self.subcomponent_cpu.uom_id.id,
            'location_id': self.env.ref('stock.stock_location_stock').id,
            'location_dest_id': self.env.ref('stock.stock_location_stock').id,
            'repair_line_type': 'add',
        })

        self.assertTrue(line, "Repair line with sub-component should be created")
        self.assertEqual(line.product_id, self.subcomponent_cpu)

    def test_05_add_invalid_component_fails(self):
        """
        Invalid product should raise ValidationError
        """
        repair = self.env['repair.order'].create({
            'product_id': self.product_final.id,
        })

        with self.assertRaises(ValidationError) as context:
            self.env['stock.move'].create({
                'name': 'Test Move',
                'repair_id': repair.id,
                'product_id': self.product_other.id,  # NOT in BoM
                'product_uom_qty': 1.0,
                'product_uom': self.product_other.uom_id.id,
                'location_id': self.env.ref('stock.stock_location_stock').id,
                'location_dest_id': self.env.ref('stock.stock_location_stock').id,
                'repair_line_type': 'add',
            })

        self.assertIn('not a component', str(context.exception),
                      "Error message should mention component restriction")

    def test_06_no_bom_empty_allowed_products(self):
        """
        Product without BoM has empty allowed list
        """
        repair = self.env['repair.order'].create({
            'product_id': self.product_no_bom.id,
        })

        self.assertEqual(len(repair.allowed_product_ids), 0,
                         "Product without BoM should have no allowed products")

    def test_07_no_bom_add_line_fails(self):
        """
        Adding line when no BoM should fail
        """
        repair = self.env['repair.order'].create({
            'product_id': self.product_no_bom.id,
        })

        with self.assertRaises(ValidationError) as context:
            self.env['stock.move'].create({
                'name': 'Test Move',
                'repair_id': repair.id,
                'product_id': self.component_screen.id,
                'product_uom_qty': 1.0,
                'product_uom': self.component_screen.uom_id.id,
                'location_id': self.env.ref('stock.stock_location_stock').id,
                'location_dest_id': self.env.ref('stock.stock_location_stock').id,
                'repair_line_type': 'add',
            })

        self.assertIn('no Bill of Materials', str(context.exception),
                      "Error should mention missing BoM")

    def test_08_change_product_updates_allowed(self):
        """
        Changing product updates allowed list
        """
        repair = self.env['repair.order'].create({
            'product_id': self.product_final.id,
        })

        initial_allowed = repair.allowed_product_ids

        repair.write({'product_id': self.product_no_bom.id})

        self.assertNotEqual(repair.allowed_product_ids, initial_allowed,
                            "Allowed products should change when product changes")
        self.assertEqual(len(repair.allowed_product_ids), 0,
                         "New product has no BoM, so no allowed products")

    def test_09_multiple_lines_valid(self):
        """
        Adding multiple valid components should succeed
        """
        repair = self.env['repair.order'].create({
            'product_id': self.product_final.id,
        })

        line1 = self.env['stock.move'].create({
            'name': 'Test Move 1',
            'repair_id': repair.id,
            'product_id': self.component_screen.id,
            'product_uom_qty': 1.0,
            'product_uom': self.component_screen.uom_id.id,
            'location_id': self.env.ref('stock.stock_location_stock').id,
            'location_dest_id': self.env.ref('stock.stock_location_stock').id,
            'repair_line_type': 'add',
        })

        line2 = self.env['stock.move'].create({
            'name': 'Test Move 2',
            'repair_id': repair.id,
            'product_id': self.component_battery.id,
            'product_uom_qty': 1.0,
            'product_uom': self.component_battery.uom_id.id,
            'location_id': self.env.ref('stock.stock_location_stock').id,
            'location_dest_id': self.env.ref('stock.stock_location_stock').id,
            'repair_line_type': 'add',
        })

        repair_moves = repair.move_ids.filtered(lambda m: m.repair_line_type == 'add')
        self.assertEqual(len(repair_moves), 2,
                         "Should have 2 repair lines")
        self.assertIn(line1, repair_moves)
        self.assertIn(line2, repair_moves)
