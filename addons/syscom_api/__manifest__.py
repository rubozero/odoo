{
    'name': 'Integración SYSCOM',
    'version': '1.0',
    'depends': [
        'base', 
        'website', 
        'website_sale',  # <--- VITAL: Agrega el carrito y productos
        'stock'          # <--- Para manejar inventarios
    ],
    'data': [
        'views/res_config_settings_view.xml',
        'views/products_template.xml',
        'views/product_detail_template.xml',
    ],
    'installable': True,
}