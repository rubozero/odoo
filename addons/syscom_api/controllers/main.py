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