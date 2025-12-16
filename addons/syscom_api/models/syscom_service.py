import requests
import logging
from odoo import models, api, _
from odoo.exceptions import UserError
from markupsafe import Markup

_logger = logging.getLogger(__name__)

class SyscomService(models.AbstractModel):
    _name = 'syscom.service'
    _description = 'Servicio de Conexión a SYSCOM'

    # URLs base según tu documentación YAML
    BASE_URL = 'https://developers.syscom.mx/api/v1'
    TOKEN_URL = 'https://developers.syscom.mx/oauth/token'

    def _get_access_token(self):
        """Obtiene un token temporal usando las credenciales guardadas."""
        # 1. Recuperar credenciales de la configuración
        Config = self.env['ir.config_parameter'].sudo()
        client_id = Config.get_param('syscom_api.client_id')
        client_secret = Config.get_param('syscom_api.client_secret')

        if not client_id or not client_secret:
            raise UserError("Error: Faltan las credenciales de SYSCOM en Ajustes.")

        # 2. Preparar la petición OAuth2
        payload = {
            'client_id': client_id,
            'client_secret': client_secret,
            'grant_type': 'client_credentials'
        }

        try:
            # 3. Solicitar el token
            response = requests.post(self.TOKEN_URL, data=payload, timeout=10)
            response.raise_for_status() # Lanza error si no es 200 OK
            
            data = response.json()
            return data.get('access_token')
            
        except Exception as e:
            _logger.error("Error conectando con SYSCOM Auth: %s", e)
            raise UserError(f"No se pudo autenticar con SYSCOM. Error: {e}")

    def search_products(self, keyword=''):
        """Busca productos en SYSCOM por palabra clave."""
        try:
            token = self._get_access_token()
        except Exception:
            return [] # Si falla la auth, devolvemos lista vacía para no romper todo
        
        headers = {
            'Authorization': f'Bearer {token}'
        }
        
        # Según tu YAML, el endpoint es /productos y el filtro es 'busqueda'
        endpoint = f'{self.BASE_URL}/productos'
        params = {}
        if keyword:
            params['busqueda'] = keyword

        try:
            _logger.info(f"Buscando en SYSCOM: {keyword}")
            response = requests.get(endpoint, headers=headers, params=params, timeout=15)
            response.raise_for_status()
            
            data = response.json()
            # Tu YAML dice que devuelve un objeto con una lista 'productos'
            return data.get('productos', [])

        except Exception as e:
            _logger.error("Error buscando productos: %s", e)
            return []
        
    def get_product_detail(self, product_id):
        """Obtiene los detalles completos de un producto por su ID."""
        try:
            token = self._get_access_token()
        except Exception:
            return None
        
        headers = {
            'Authorization': f'Bearer {token}'
        }
        
        # Endpoint: /productos/{id}
        endpoint = f'{self.BASE_URL}/productos/{product_id}'

        try:
            _logger.info(f"Consultando producto ID: {product_id}")
            response = requests.get(endpoint, headers=headers, timeout=15)
            response.raise_for_status()
            
            data = response.json()
            # SYSCOM suele devolver el objeto directo o dentro de una clave, 
            # asumiremos que lo devuelve directo o ajustaremos según la respuesta.
            if data.get('descripcion'):
                data['descripcion'] = Markup(data['descripcion'])

            return data

        except Exception as e:
            _logger.error("Error obteniendo detalle del producto %s: %s", product_id, e)
            return None