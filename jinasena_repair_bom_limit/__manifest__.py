# -*- coding: utf-8 -*-
{
    'name': 'Jinasena Repair BoM Limit',
    'version': '17.0.1.0.0',
    'category': 'Manufacturing',
    'summary': 'Restrict Repair Order Lines to Product BoM Components',
    'description': """
        Repair Order BoM Component Restriction
        =======================================

        This module ensures that repair order lines can only contain components
        that are defined in the Bill of Materials (BoM) of the product being repaired.

        Features:
        ---------
        * Restricts line items to BoM components only
        * Supports multi-level BoM (flattened sub-components)
        * Validation errors for unauthorized products
        * Dynamic domain updates when product to repair changes
        * User-friendly info messages when no BoM exists
    """,
    'author': 'Sanjaya Weerasinghe',
    'license': 'LGPL-3',
    'depends': [
        'repair',
        'mrp',
    ],
    'data': [
        'views/mrp_repair_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}
