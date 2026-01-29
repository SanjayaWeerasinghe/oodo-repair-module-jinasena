# Setup Instructions

This document provides step-by-step instructions for setting up and running the Jinasena Repair BoM Limit module for Odoo 17.

## Prerequisites

- Docker and Docker Compose installed
- At least 4GB of available RAM
- Port 8069 available on your machine

## Quick Start

### Step 1: Start Odoo

Navigate to the project directory and start the Docker containers:

```bash
cd /path/to/project
docker-compose up -d
```

Wait approximately 30 seconds for Odoo to fully start.

### Step 2: Access Odoo

Open your web browser and go to:

```
http://localhost:8069
```

### Step 3: Create Database

Fill in the database creation form:

- Master Password: admin
- Database Name: jinasena_test
- Email: admin@example.com
- Password: admin
- Language: English
- Country: Your country
- Load demonstration data: Check this box

Click "Create Database" and wait 2-3 minutes.

Note: Odoo's demonstration data includes products with Bills of Materials that can be used immediately for testing.

### Step 4: Install Required Apps

After logging in, install the dependencies first:

1. Click "Apps" in the top menu
2. Remove any search filters
3. Search for "Manufacturing" and click Install
4. Wait for installation to complete
5. Go back to Apps
6. Search for "Repair" and click Install
7. Wait for installation to complete

### Step 5: Install Jinasena Module

1. Go to Apps menu
2. Search for "Jinasena"
3. Find "Jinasena Repair BoM Limit"
4. Click Install
5. Wait for installation to complete

## Testing the Module

### Test 1: Using Existing Demo Data

1. Navigate to Repair > Repair Orders
2. Click Create
3. Select "Desk Combination" as the product to repair
4. Go to the Parts tab
5. Click "Add a line"
6. Observe that the product dropdown shows only 3 components:
   - Office Chair Black
   - Corner Desk Left Sit
   - Drawer Black
7. Select any component and add it
8. Save the repair order

### Test 2: Multi-Level BoM

1. Navigate to Repair > Repair Orders
2. Click Create
3. Select "Table Top" as the product to repair
4. Go to the Parts tab
5. Click "Add a line"
6. Observe that the dropdown shows components from multiple BoM levels
7. You should see both direct components and sub-components

### Test 3: Validation Error

To test that the validation blocks invalid products, run this command in your terminal:

```bash
docker-compose exec web odoo shell -d jinasena_test --db_host=db --db_user=odoo --db_password=odoo
```

Then in the Odoo shell, paste this code:

```python
desk = env['product.product'].search([('default_code', '=', 'FURN_7800')], limit=1)
repair = env['repair.order'].create({'product_id': desk.id})

invalid_product = env['product.product'].search([
    ('default_code', 'not in', ['FURN_0269', 'FURN_1118', 'FURN_8900', 'FURN_7800']),
    ('type', '=', 'product')
], limit=1)

try:
    move = env['stock.move'].create({
        'name': 'Test',
        'repair_id': repair.id,
        'product_id': invalid_product.id,
        'product_uom_qty': 1.0,
        'product_uom': invalid_product.uom_id.id,
        'location_id': env.ref('stock.stock_location_stock').id,
        'location_dest_id': env.ref('stock.stock_location_stock').id,
        'repair_line_type': 'add',
    })
except Exception as e:
    print(str(e))
```

You should see a ValidationError message.

Type `exit()` to leave the shell.

## Running Automated Tests

Execute the following command to run all unit tests:

```bash
docker-compose exec web odoo -d jinasena_test --test-enable --db_host=db --db_user=odoo --db_password=odoo -u jinasena_repair_bom_limit --stop-after-init
```

Look for this line in the output:

```
0 failed, 0 error(s) of 9 tests
```

This confirms all tests passed successfully.

## Stopping the Environment

To stop the Docker containers:

```bash
docker-compose stop
```

To stop and remove all containers:

```bash
docker-compose down
```

To stop and remove all containers including data:

```bash
docker-compose down -v
```

## Alternative Setup Without Docker

If you have Odoo 17 installed locally:

1. Copy the jinasena_repair_bom_limit folder to your Odoo addons directory

2. Restart your Odoo service

3. Update the apps list in Odoo

4. Follow steps 4-5 from the Quick Start section above

## Database Connection Parameters

When running Odoo commands from the terminal, always include these parameters:

```
--db_host=db --db_user=odoo --db_password=odoo
```

Example:

```bash
docker-compose exec web odoo -d jinasena_test --db_host=db --db_user=odoo --db_password=odoo -u jinasena_repair_bom_limit
```

## Troubleshooting

### Port 8069 already in use

Edit docker-compose.yml and change the port mapping:

```yaml
ports:
  - "8070:8069"
```

Then access Odoo at http://localhost:8070

### Containers not starting

Check the logs:

```bash
docker-compose logs -f web
```

Look for error messages and ensure PostgreSQL is running.

### Module not appearing in Apps

Update the apps list and restart:

```bash
docker-compose exec web odoo -d jinasena_test -u all --db_host=db --db_user=odoo --db_password=odoo --stop-after-init
docker-compose restart web
```

Wait 30 seconds, then refresh your browser and search again.

### Module fails to install

If module installation fails, try upgrading it: (cus for me it didnt work probably cus im using win and docker running the Db and the web in seperate contaainers so web could not directly do it)

```bash
docker-compose exec web odoo -d jinasena_test -u jinasena_repair_bom_limit --db_host=db --db_user=odoo --db_password=odoo --stop-after-init
docker-compose restart web
```

To reinstall from scratch:

```bash
docker-compose exec web odoo -d jinasena_test -i jinasena_repair_bom_limit --db_host=db --db_user=odoo --db_password=odoo --stop-after-init
docker-compose restart web
```

### Database connection errors in shell

Make sure you include all three connection parameters:
- --db_host=db
- --db_user=odoo
- --db_password=odoo

## File Locations

When using Docker, files are mounted at:

- Module code: /mnt/extra-addons/jinasena_repair_bom_limit
- Odoo installation: /usr/lib/python3/dist-packages/odoo

## Additional Commands

View running containers:

```bash
docker-compose ps
```

View Odoo logs:

```bash
docker-compose logs -f web
```

Access Odoo shell:

```bash
docker-compose exec web odoo shell -d jinasena_test --db_host=db --db_user=odoo --db_password=odoo
```

Restart specific container:

```bash
docker-compose restart web
```

## Common Commands Reference

Update apps list:
```bash
docker-compose exec web odoo -d jinasena_test -u all --db_host=db --db_user=odoo --db_password=odoo --stop-after-init
```

Install module:
```bash
docker-compose exec web odoo -d jinasena_test -i jinasena_repair_bom_limit --db_host=db --db_user=odoo --db_password=odoo --stop-after-init
```

Upgrade module:
```bash
docker-compose exec web odoo -d jinasena_test -u jinasena_repair_bom_limit --db_host=db --db_user=odoo --db_password=odoo --stop-after-init
```

Run tests:
```bash
docker-compose exec web odoo -d jinasena_test --test-enable --db_host=db --db_user=odoo --db_password=odoo -u jinasena_repair_bom_limit --stop-after-init
```

Open Odoo shell:
```bash
docker-compose exec web odoo shell -d jinasena_test --db_host=db --db_user=odoo --db_password=odoo
```

Restart container:
```bash
docker-compose restart web
```

## Summary

After following these steps, you should have:

1. Odoo 17 running with the Jinasena Repair BoM Limit module installed
2. Demonstration data loaded for testing
3. Ability to create repair orders with BoM-restricted parts
4. All automated tests passing

The module is now ready for evaluation and demonstration.
