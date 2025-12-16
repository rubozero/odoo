from odoo import http
from odoo.http import request

class SyscomController(http.Controller):
    
    @http.route('/syscom', type='http', auth='public', website=True)
    def shop_syscom(self, busqueda='', **kwargs):
        service = request.env['syscom.service'].sudo()
        products = service.search_products(busqueda if busqueda else 'cctv')
        return request.render('syscom_api.products_page', {
            'products': products,
            'search_term': busqueda,
        })
    
    @http.route('/syscom/product/<string:product_id>', type='http', auth='public', website=True)
    def product_detail(self, product_id, **kwargs):
        service = request.env['syscom.service'].sudo()
        product = service.get_product_detail(product_id)
        if not product:
            return request.redirect('/syscom')
        return request.render('syscom_api.product_detail_page', {'product': product})

    @http.route('/syscom/cart/add', type='http', auth='public', methods=['POST'], website=True)
    def cart_add(self, **post):
        product_id_syscom = post.get('product_id')
        service = request.env['syscom.service'].sudo()
        
        # 1. Obtener datos frescos (precio real)
        product_data = service.get_product_detail(product_id_syscom)
        if not product_data:
            return request.redirect('/syscom')

        # 2. Sincronizar con Odoo
        odoo_product_id = service.import_product_to_odoo(product_data)
        
        # 3. Agregar a la Orden de Venta
        order = request.website.sale_get_order(force_create=True)
        order._cart_update(product_id=odoo_product_id, add_qty=1)
        
        return request.redirect('/shop/cart')