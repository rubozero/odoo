from odoo import models, fields

class TodoTask(models.Model):
    _name = 'todo.task'
    _description = 'To-do Task'

    name = fields.Char(string='Description', required=True)
    is_done = fields.Boolean(string='Done?', default=False)
    # Campo para seleccionar un usuario (Muchos a Uno)
    user_id = fields.Many2one('res.users', string='Assigned to')