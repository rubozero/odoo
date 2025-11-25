{
    'name': 'Mi Primer Modulo',
    'version': '1.0',
    'summary': 'Modulo de prueba para desarrollo local',
    'description': 'Este es mi primer modulo creado en Docker con VS Code',
    'author': 'Tu Nombre',
    'depends': ['base'],
    'data': [
        'security/ir.model.access.csv',
        'views/todo_views.xml',
    ],
    'installable': True,
    'application': True,
}