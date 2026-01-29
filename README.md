# Jinasena Repair BoM Limit

Version: 17.0.1.0.0
License: LGPL-3
Author: Sanjaya Weerasinghe

## Overview

This Odoo 17 module restricts repair order line items to only components defined in the Bill of Materials (BoM) of the product being repaired. When creating a repair order, users can only add parts that exist in the product's BoM structure, including components from multi-level BoMs.

## Features

- Restricts repair line products to BoM components only
- Supports multi-level Bill of Materials with flattened sub-components
- Validates products on save with user-friendly error messages
- Dynamic dropdown filtering based on selected product
- Alert messages when product has no BoM defined
- Backend validation prevents API bypass attempts

## Requirements

- Odoo 17.0 Community or Enterprise
- Python 3.10 or higher
- PostgreSQL 12 or higher
- Dependencies: repair, mrp (Odoo core modules)

## Installation

### Method 1: Docker Installation

1. Ensure Docker and Docker Compose are installed on your system

2. Place the module in your project directory:
   ```
   your_project/
   ├── jinasena_repair_bom_limit/
   └── docker-compose.yml
   ```

3. Start the containers:
   ```
   docker-compose up -d
   ```

4. Wait approximately 30 seconds for Odoo to start

5. Access Odoo at http://localhost:8069

6. Create a new database and enable demonstration data during creation

7. Install the module:
   - Go to Apps menu
   - Remove the "Apps" filter
   - Search for "Jinasena Repair BoM Limit"
   - Click Install

### Method 2: Manual Installation

1. Copy the module to your Odoo addons directory:
   ```
   cp -r jinasena_repair_bom_limit /path/to/odoo/addons/
   ```

2. Restart your Odoo service

3. Update the apps list in Odoo

4. Install the module from the Apps menu

## Usage

### Creating a Repair Order

1. Navigate to Repair > Repair Orders

2. Click Create

3. Select a Product to Repair

4. If the product has a Bill of Materials, you can add repair parts

5. Click "Add a line" in the Parts tab

6. The product dropdown will show only components from the BoM

7. Select the component you want to add

8. Set the quantity and save

### Products Without BoM

If you select a product that has no Bill of Materials defined, an alert message will appear indicating that no BoM is available. You will not be able to add any repair parts until a BoM is created for that product.

### Multi-Level BoM Support

The module automatically includes all sub-components from nested BoMs. For example, if Product A has a BoM containing Component B, and Component B itself has a BoM containing Parts C and D, then a repair order for Product A will allow adding Component B, Part C, or Part D.

## Validation

The module provides two layers of validation:

1. UI Domain Filter: The product dropdown is filtered to show only valid BoM components
2. Backend Constraint: A database constraint prevents invalid products from being added, even via API or XML-RPC

If you attempt to add a product that is not in the BoM (for example, through an API call), a ValidationError will be raised with a message listing the allowed components.

## Testing

### Manual Testing

Use Odoo's existing demonstration data for testing:

1. Navigate to Repair > Repair Orders and create a new repair order
2. Select a product with a BoM such as "Desk Combination" as the product to repair
3. Verify that only BoM components appear in the product dropdown
4. Add a valid component and save successfully
5. To test the no-BoM scenario, select a simple product without a BoM
6. Verify that an alert message appears and no products can be added

### Automated Tests

Run the test suite:

```
docker-compose exec web odoo -d your_database --test-enable --db_host=db --db_user=odoo --db_password=odoo -u jinasena_repair_bom_limit --stop-after-init
```

Expected output: 9 tests should pass with 0 failures

Test coverage includes:
- Allowed products computation
- Multi-level BoM component inclusion
- Valid component addition (positive tests)
- Invalid component blocking (negative tests)
- Empty allowed products for products without BoM
- Dynamic updates when product changes

## Known Limitations

1. When multiple BoMs exist for a product, the module uses the default BoM selected by Odoo's standard BoM finding logic

2. The module applies restrictions to repair parts (stock moves with repair_line_type='add'). Other move types (remove, recycle) are not restricted

3. Both intermediate assemblies and their sub-components appear in the dropdown. This provides maximum flexibility but may result in longer lists for complex BoM structures

## Technical Details

### Module Structure

```
jinasena_repair_bom_limit/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   ├── repair_order.py       # Extends repair.order with allowed_product_ids
│   └── stock_move.py          # Extends stock.move with validation
├── views/
│   └── mrp_repair_views.xml   # UI modifications for domain and alerts
├── tests/
│   ├── __init__.py
│   └── test_repair_bom_limit.py  # 9 unit tests
└── static/
    └── description/
        └── icon.png
```

### Key Components

repair_order.py:
- Adds computed field allowed_product_ids to repair.order
- Implements recursive BoM traversal for multi-level support
- Provides onchange warning for products without BoM

stock_move.py:
- Adds validation constraint to stock.move
- Checks products against allowed_product_ids when repair_line_type is 'add'
- Raises ValidationError with helpful messages for invalid products

mrp_repair_views.xml:
- Adds invisible field to store allowed products
- Applies domain filter to product field in move_ids
- Shows alert message when no BoM is available

## Troubleshooting

### Module does not appear in Apps list

Update the apps list:
```bash
docker-compose exec web odoo -d your_database -u all --db_host=db --db_user=odoo --db_password=odoo --stop-after-init
docker-compose restart web
```

### Module installation fails

Upgrade the module:
```bash
docker-compose exec web odoo -d your_database -u jinasena_repair_bom_limit --db_host=db --db_user=odoo --db_password=odoo --stop-after-init
docker-compose restart web
```

Reinstall the module:
```bash
docker-compose exec web odoo -d your_database -i jinasena_repair_bom_limit --db_host=db --db_user=odoo --db_password=odoo --stop-after-init
docker-compose restart web
```

### ValidationError on valid product

Ensure the Bill of Materials is properly configured with type='normal' and that all component products are active.

### Sub-components not appearing

Verify that intermediate components have their own BoMs defined. The recursive traversal only includes sub-components if their parent component has a BoM.

## Support

For issues or questions, refer to the SUBMISSION_GUIDE.md file for detailed information about the module implementation and testing procedures.

## License

This module is licensed under LGPL-3.0. See the LICENSE file for full details.
