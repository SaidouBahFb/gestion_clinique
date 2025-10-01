{
    'name': "Gestion Clinique",
    'version': '1.4',
    'summary': "Application pour gérer une clinique",
    'sequence': -1000,
    'description': """ 
       Application complète pour gérer une clinique.
        Fonctionnalités principales :
        Fonctionnalités principales :
        - Gestion des patients et dossiers médicaux
        - Gestion des praticiens (médecins, infirmiers, personnel)
        - Gestion des rendez-vous et planning
        - Gestion des consultations et hospitalisations
        - Gestion des prescriptions et de la pharmacie
        - Gestion des examens de laboratoire et imagerie
        - Facturation, assurances et paiements
        - Rapports médicaux et statistiques d’activité
        - Gestion des services et unités de soins
        - Interface moderne, responsive et sécurisée
       """,
    'category': 'tp',
    'depends': ['base', 'mail'],
    'data': [
        'security/ir.model.access.csv',
        'data/sequences.xml',
        'views/patient_views.xml',
        'views/patient_form_simple.xml',
        'views/medecin_views.xml',
        'views/medecin_form_simple.xml',
        'views/rendezvous_views.xml',
        'views/consultation_views.xml',
        'views/prescription_views.xml',
        'views/dashboard_simple.xml',
        'views/menus.xml',
    ],
    'demo': [
        'data/demo_tarifs_gnf.xml',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
    'author': "Saidou BAH",
    'auto_install': False,
}