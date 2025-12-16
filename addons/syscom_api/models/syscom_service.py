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
        """Busca productos y limpia los precios para que se vean en el catálogo."""
        try:
            token = self._get_access_token()
        except Exception:
            return []
        
        headers = {'Authorization': f'Bearer {token}'}
        endpoint = f'{self.BASE_URL}/productos'
        params = {}
        if keyword:
            params['busqueda'] = keyword

        try:
            _logger.info(f"Buscando en SYSCOM: {keyword}")
            response = requests.get(endpoint, headers=headers, params=params, timeout=15)
            response.raise_for_status()
            
            data = response.json()
            products = data.get('productos', [])

            # --- NUEVO: Bucle para arreglar precio y stock tarjeta por tarjeta ---
            for prod in products:
                # 1. CORRECCIÓN DE PRECIO
                precio_raw = prod.get('precio_lista')
                
                # Si es 0 o None, buscamos en el diccionario 'precios'
                if not precio_raw and 'precios' in prod:
                    precio_raw = prod['precios'].get('precio_lista')

                # Convertir a número (float)
                try:
                    if isinstance(precio_raw, str):
                        precio_raw = precio_raw.replace('$', '').replace(',', '').strip()
                    prod['precio_lista'] = float(precio_raw) if precio_raw else 0.0
                except:
                    prod['precio_lista'] = 0.0
                
                # 2. CORRECCIÓN DE STOCK (Prevención)
                stock_raw = prod.get('total_existencia')
                if stock_raw is None and 'existencia' in prod:
                     stock_raw = prod['existencia'].get('nuevo')
                
                try:
                    prod['total_existencia'] = int(float(stock_raw)) if stock_raw else 0
                except:
                    prod['total_existencia'] = 0
            # ---------------------------------------------------------------

            return products

        except Exception as e:
            _logger.error("Error buscando productos: %s", e)
            return []
        
    def get_product_detail(self, product_id):
        """Obtiene detalle y extrae el precio de la estructura anidada."""
        try:
            token = self._get_access_token()
            headers = {'Authorization': f'Bearer {token}'}
            endpoint = f'{self.BASE_URL}/productos/{product_id}'
            
            _logger.info(f"--- CONSULTANDO: {product_id} ---")

            response = requests.get(endpoint, headers=headers, timeout=15)
            response.raise_for_status()
            data = response.json()

            # --- CORRECCIONES DE DATOS ---

            # 1. HTML Seguro
            if data.get('descripcion'):
                data['descripcion'] = Markup(data['descripcion'])

            # 2. Convertir Stock
            stock_raw = data.get('total_existencia')
            # Fallback: A veces viene dentro de 'existencia' -> 'nuevo'
            if stock_raw is None and 'existencia' in data:
                 stock_raw = data['existencia'].get('nuevo')

            try:
                data['total_existencia'] = int(float(stock_raw)) if stock_raw is not None else 0
            except:
                data['total_existencia'] = 0

            # 3. Convertir Precio (AQUÍ ESTABA EL ERROR)
            precio_raw = data.get('precio_lista')
            
            # NUEVO: Si no está en la raíz, buscar dentro del diccionario 'precios'
            if not precio_raw and 'precios' in data:
                precio_raw = data['precios'].get('precio_lista')
                # O si prefieres el precio con descuento:
                # precio_raw = data['precios'].get('precio_descuento')

            try:
                if isinstance(precio_raw, str):
                    precio_raw = precio_raw.replace('$', '').replace(',', '').strip()
                data['precio_lista'] = float(precio_raw) if precio_raw else 0.0
            except:
                data['precio_lista'] = 0.0
                
            return data

        except Exception as e:
            _logger.error("Error obteniendo detalle %s: %s", product_id, e)
            return None