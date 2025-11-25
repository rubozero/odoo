from odoo import fields, models

class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    syscom_client_id = fields.Char(
        string='SYSCOM Client ID',
        config_parameter='syscom_api.client_id'
    )
    syscom_client_secret = fields.Char(
        string='SYSCOM Client Secret',
        config_parameter='syscom_api.client_secret'
    )