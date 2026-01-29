# Submission Package

Jinasena Repair BoM Limit Module for Odoo 17
Candidate: Sanjaya Weerasinghe

## Contents

This submission includes:

1. Complete module source code in jinasena_repair_bom_limit/
2. Docker Compose configuration for testing
3. Documentation (README.md and SETUP.md)
4. Automated test suite (9 tests)

## Requirements Met

All mandatory requirements (F-1 through F-5) and optional requirements (F-6, F-7) have been implemented.

F-1: Product dropdown filtered to BoM components only - Implemented
F-2: ValidationError for unauthorized products - Implemented
F-3: Multi-level BoM support with flattened components - Implemented
F-4: Empty list and info message when no BoM exists - Implemented
F-5: Works in repair and quotation states - Implemented
F-6: Dynamic refresh when product changes - Implemented
F-7: Unit tests with positive and negative cases - Implemented (9 tests)

## Installation and Testing

See SETUP.md for detailed installation instructions.

Quick start:
1. Run docker-compose up -d
2. Access http://localhost:8069
3. Create database with demo data enabled
4. Install Manufacturing, Repair, then Jinasena Repair BoM Limit modules
5. Test with existing demo products like Desk Combination

## Test Results

All 9 automated tests pass successfully:
- test_01_allowed_products_computed
- test_02_multi_level_bom_components
- test_03_add_valid_component_success
- test_04_add_valid_subcomponent_success
- test_05_add_invalid_component_fails
- test_06_no_bom_empty_allowed_products
- test_07_no_bom_add_line_fails
- test_08_change_product_updates_allowed
- test_09_multiple_lines_valid

## Technical Details

Module Architecture:
- repair_order.py: Extends repair.order with allowed_product_ids computed field
- stock_move.py: Extends stock.move with validation constraint
- mrp_repair_views.xml: Adds domain filter and alert messages
- test_repair_bom_limit.py: Comprehensive test coverage

Key Features:
- Two-layer validation (UI domain filter and backend constraint)
- Recursive BoM traversal for multi-level support
- User-friendly error messages
- No core modifications

## Code Quality

- PEP 8 compliant
- LGPL-3 license
- No linting errors
- Follows Odoo development guidelines
- Comprehensive inline documentation

## Demonstration

The module can be tested immediately using Odoo's built-in demonstration data. Products like Desk Combination and Table Top have multi-level BoMs that demonstrate all features.

Manual testing procedure:
1. Create repair order for Desk Combination
2. Verify product dropdown shows only: Office Chair Black, Corner Desk Left Sit, Drawer Black
3. Add valid component successfully
4. Attempt to add invalid product via Odoo shell to verify ValidationError

Automated testing:
Run: docker-compose exec web odoo -d jinasena_test --test-enable --db_host=db --db_user=odoo --db_password=odoo -u jinasena_repair_bom_limit --stop-after-init

Expected result: 0 failed, 0 error(s) of 9 tests

## Contact

For questions regarding this submission, please contact the development team.
