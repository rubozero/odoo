from odoo import http
from odoo.http import request

class SyscomController(http.Controller):
    
    @http.route('/syscom', type='http', auth='public', website=True)
    def shop_syscom(self, busqueda='', **kwargs):
        """
        Ruta principal: http://localhost:8069/syscom
        Acepta un parámetro opcional ?busqueda=algo
        """
        # 1. Llamamos a nuestro servicio (el cerebro que ya probamos)
        service = request.env['syscom.service'].sudo()
        
        # 2. Buscamos los productos (si no hay búsqueda, trae vacio o default)
        # Si quieres que siempre cargue algo al inicio, cambia '' por 'cctv' o similar
        products = service.search_products(busqueda if busqueda else 'cctv')
        
        # 3. Preparamos los datos para la vista
        vals = {
            'products': products,
            'search_term': busqueda,
        }
        
        # 4. Renderizamos la plantilla (que crearemos en el siguiente paso)
        return request.render('syscom_api.products_page', vals)
    
    @http.route('/syscom/product/<string:product_id>', type='http', auth='public', website=True)
    def product_detail(self, product_id, **kwargs):
        """
        Ruta de detalle: http://localhost:8069/syscom/product/12345
        """
        # 1. Llamar al servicio
        service = request.env['syscom.service'].sudo()
        
        # 2. Obtener el detalle
        product = service.get_product_detail(product_id)
        
        # 3. Si no existe o falla, redirigir al catálogo
        if not product:
            return request.redirect('/syscom')
            
        vals = {
            'product': product,
        }
        
        # 4. Renderizar la plantilla de detalle (que crearemos enseguida)
        return request.render('syscom_api.product_detail_page', vals)