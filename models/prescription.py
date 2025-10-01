# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from datetime import datetime, timedelta

class Prescription(models.Model):
    _name = 'clinique.prescription'
    _description = "Prescription médicale (Ordonnance)"
    _order = 'date_prescription desc'
    _rec_name = 'name'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    # Informations principales
    name = fields.Char(
        string="Numéro d'ordonnance",
        default=lambda self: _('New'),
        readonly=True,
        copy=False
    )
    
    # Participants
    patient_id = fields.Many2one(
        'clinique.patient',
        string='Patient',
        required=True,
        ondelete='cascade'
    )
    
    medecin_id = fields.Many2one(
        'clinique.medecin',
        string='Médecin prescripteur',
        required=True,
        ondelete='cascade'
    )
    
    # Lien avec consultation
    consultation_id = fields.Many2one(
        'clinique.consultation',
        string='Consultation associée',
        help="Consultation durant laquelle cette prescription a été établie"
    )
    
    # Informations temporelles
    date_prescription = fields.Datetime(
        string='Date de prescription',
        required=True,
        default=fields.Datetime.now
    )
    
    date_validite = fields.Date(
        string='Valable jusqu\'au',
        help="Date limite de validité de l'ordonnance"
    )
    
    duree_traitement_jours = fields.Integer(
        string='Durée du traitement (jours)',
        help="Durée totale du traitement en jours"
    )
    
    # Type de prescription
    type_prescription = fields.Selection([
        ('medicaments', 'Médicaments'),
        ('examens', 'Examens médicaux'),
        ('kinesitherapie', 'Kinésithérapie'),
        ('analyses', 'Analyses biologiques'),
        ('radio', 'Radiologie/Imagerie'),
        ('soins', 'Soins infirmiers'),
        ('regime', 'Régime alimentaire'),
        ('mixte', 'Prescription mixte')
    ], string='Type de prescription', required=True, default='medicaments')
    
    # Statut
    state = fields.Selection([
        ('brouillon', 'Brouillon'),
        ('validee', 'Validée'),
        ('delivree', 'Délivrée'),
        ('terminee', 'Traitement terminé'),
        ('annulee', 'Annulée')
    ], string='Statut', default='brouillon', required=True, tracking=True)
    
    # Médicaments prescrits
    medicament_ids = fields.One2many(
        'clinique.prescription.ligne',
        'prescription_id',
        string='Médicaments prescrits'
    )
    
    # Instructions générales
    instructions_generales = fields.Text(
        string='Instructions générales',
        help="Instructions globales pour le patient"
    )
    
    precautions = fields.Text(
        string='Précautions',
        help="Précautions particulières à prendre"
    )
    
    contre_indications = fields.Text(
        string='Contre-indications',
        help="Contre-indications à surveiller"
    )
    
    # Examens prescrits
    examens_prescrits = fields.Text(
        string='Examens prescrits',
        help="Liste des examens médicaux prescrits"
    )
    
    # Soins prescrits
    soins_prescrits = fields.Text(
        string='Soins prescrits',
        help="Kinésithérapie, soins infirmiers, etc."
    )
    
    # Informations de délivrance
    pharmacie = fields.Char(
        string='Pharmacie',
        help="Nom de la pharmacie où l'ordonnance a été délivrée"
    )
    
    date_delivrance = fields.Datetime(
        string='Date de délivrance',
        readonly=True
    )
    
    pharmacien = fields.Char(
        string='Pharmacien',
        help="Nom du pharmacien qui a délivré l'ordonnance"
    )
    
    # Coût et remboursement
    cout_total_estime = fields.Monetary(
        string='Coût total estimé',
        currency_field='currency_id',
        compute='_compute_cout_total',
        store=True
    )
    
    montant_rembourse = fields.Monetary(
        string='Montant remboursé',
        currency_field='currency_id'
    )
    
    reste_a_charge = fields.Monetary(
        string='Reste à charge',
        currency_field='currency_id',
        compute='_compute_reste_a_charge',
        store=True
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        string='Devise',
        default=lambda self: self._get_gnf_currency()
    )
    
    # Suivi du traitement
    observance = fields.Selection([
        ('excellente', 'Excellente'),
        ('bonne', 'Bonne'),
        ('moyenne', 'Moyenne'),
        ('mauvaise', 'Mauvaise'),
        ('non_evaluee', 'Non évaluée')
    ], string='Observance du traitement', default='non_evaluee')
    
    effets_secondaires = fields.Text(
        string='Effets secondaires signalés',
        help="Effets secondaires rapportés par le patient"
    )
    
    efficacite = fields.Selection([
        ('tres_efficace', 'Très efficace'),
        ('efficace', 'Efficace'),
        ('peu_efficace', 'Peu efficace'),
        ('inefficace', 'Inefficace'),
        ('non_evaluee', 'Non évaluée')
    ], string='Efficacité du traitement', default='non_evaluee')
    
    # Renouvellement
    renouvelable = fields.Boolean(
        string='Renouvelable',
        default=False,
        help="Indique si l'ordonnance peut être renouvelée"
    )
    
    nombre_renouvellements = fields.Integer(
        string='Nombre de renouvellements autorisés',
        default=0
    )
    
    renouvellements_effectues = fields.Integer(
        string='Renouvellements effectués',
        default=0,
        readonly=True
    )
    
    ordonnance_origine_id = fields.Many2one(
        'clinique.prescription',
        string='Ordonnance d\'origine',
        help="Ordonnance originale en cas de renouvellement"
    )
    
    renouvellement_ids = fields.One2many(
        'clinique.prescription',
        'ordonnance_origine_id',
        string='Renouvellements'
    )
    
    # Notes et observations
    notes_pharmacien = fields.Text(
        string='Notes du pharmacien',
        help="Observations du pharmacien lors de la délivrance"
    )
    
    notes_patient = fields.Text(
        string='Notes du patient',
        help="Retours du patient sur le traitement"
    )
    
    # Informations de création
    date_creation = fields.Datetime(
        string='Date de création',
        default=fields.Datetime.now,
        readonly=True
    )
    
    created_by = fields.Many2one(
        'res.users',
        string='Créé par',
        default=lambda self: self.env.user,
        readonly=True
    )
    
    # Champs calculés
    nombre_medicaments = fields.Integer(
        string='Nombre de médicaments',
        compute='_compute_nombre_medicaments',
        store=True
    )
    
    def _get_gnf_currency(self):
        """Récupère la devise Franc Guinéen (GNF)"""
        gnf_currency = self.env['res.currency'].search([('name', '=', 'GNF')], limit=1)
        if not gnf_currency:
            # Si GNF n'existe pas, utiliser la devise de la société par défaut
            return self.env.company.currency_id
        return gnf_currency
    
    @api.depends('medicament_ids')
    def _compute_nombre_medicaments(self):
        """Calcule le nombre de médicaments prescrits"""
        for prescription in self:
            prescription.nombre_medicaments = len(prescription.medicament_ids)
    
    @api.depends('medicament_ids.prix_total')
    def _compute_cout_total(self):
        """Calcule le coût total de l'ordonnance"""
        for prescription in self:
            prescription.cout_total_estime = sum(prescription.medicament_ids.mapped('prix_total'))
    
    @api.depends('cout_total_estime', 'montant_rembourse')
    def _compute_reste_a_charge(self):
        """Calcule le reste à charge pour le patient"""
        for prescription in self:
            prescription.reste_a_charge = prescription.cout_total_estime - prescription.montant_rembourse
    
    @api.model
    def create(self, vals):
        """Génère automatiquement le numéro d'ordonnance"""
        if vals.get('name', _('New')) == _('New'):
            vals['name'] = self.env['ir.sequence'].next_by_code('clinique.prescription') or _('New')
        
        # Calcule la date de validité (3 mois par défaut)
        if 'date_validite' not in vals:
            date_prescription = fields.Datetime.from_string(vals.get('date_prescription', fields.Datetime.now()))
            vals['date_validite'] = (date_prescription + timedelta(days=90)).date()
        
        return super(Prescription, self).create(vals)
    
    def name_get(self):
        """Personnalise l'affichage du nom"""
        result = []
        for prescription in self:
            date_str = prescription.date_prescription.strftime('%d/%m/%Y') if prescription.date_prescription else ''
            name = f"Ordonnance {prescription.name} - {prescription.patient_id.name} - {date_str}"
            result.append((prescription.id, name))
        return result
    
    def action_valider(self):
        """Valide l'ordonnance"""
        for prescription in self:
            if prescription.state != 'brouillon':
                raise ValidationError("Seules les prescriptions en brouillon peuvent être validées.")
            
            if not prescription.medicament_ids and not prescription.examens_prescrits and not prescription.soins_prescrits:
                raise ValidationError("Une prescription doit contenir au moins un médicament, examen ou soin.")
            
            prescription.state = 'validee'
        return True
    
    def action_delivrer(self):
        """Marque l'ordonnance comme délivrée"""
        for prescription in self:
            if prescription.state != 'validee':
                raise ValidationError("Seules les prescriptions validées peuvent être délivrées.")
            
            prescription.write({
                'state': 'delivree',
                'date_delivrance': fields.Datetime.now()
            })
        return True
    
    def action_terminer_traitement(self):
        """Marque le traitement comme terminé"""
        for prescription in self:
            if prescription.state not in ['validee', 'delivree']:
                raise ValidationError("Seules les prescriptions validées ou délivrées peuvent être terminées.")
            
            prescription.state = 'terminee'
        return True
    
    def action_annuler(self):
        """Annule l'ordonnance"""
        for prescription in self:
            if prescription.state == 'delivree':
                raise ValidationError("Une ordonnance déjà délivrée ne peut pas être annulée.")
            
            prescription.state = 'annulee'
        return True
    
    def action_renouveler(self):
        """Crée un renouvellement de l'ordonnance"""
        self.ensure_one()
        
        if not self.renouvelable:
            raise ValidationError("Cette ordonnance n'est pas renouvelable.")
        
        if self.renouvellements_effectues >= self.nombre_renouvellements:
            raise ValidationError("Le nombre maximum de renouvellements a été atteint.")
        
        # Crée une nouvelle prescription basée sur celle-ci
        nouvelles_lignes = []
        for ligne in self.medicament_ids:
            nouvelles_lignes.append((0, 0, {
                'medicament': ligne.medicament,
                'dosage': ligne.dosage,
                'posologie': ligne.posologie,
                'duree_jours': ligne.duree_jours,
                'quantite': ligne.quantite,
                'instructions': ligne.instructions,
                'prix_unitaire': ligne.prix_unitaire,
            }))
        
        nouvelle_prescription = self.create({
            'patient_id': self.patient_id.id,
            'medecin_id': self.medecin_id.id,
            'type_prescription': self.type_prescription,
            'instructions_generales': self.instructions_generales,
            'precautions': self.precautions,
            'medicament_ids': nouvelles_lignes,
            'ordonnance_origine_id': self.id,
            'renouvelable': self.renouvelable,
            'nombre_renouvellements': max(0, self.nombre_renouvellements - 1),
        })
        
        # Met à jour le compteur de renouvellements
        self.renouvellements_effectues += 1
        
        return {
            'type': 'ir.actions.act_window',
            'name': 'Renouvellement d\'ordonnance',
            'res_model': 'clinique.prescription',
            'res_id': nouvelle_prescription.id,
            'view_mode': 'form',
            'target': 'current',
        }
    
    def action_imprimer_ordonnance(self):
        """Imprime l'ordonnance"""
        return self.env.ref('gestion_clinique.report_prescription').report_action(self)
    
    def action_view_renouvellements(self):
        """Action pour afficher les renouvellements de la prescription"""
        action = self.env.ref('gestion_clinique.action_prescriptions').read()[0]
        action['domain'] = [('prescription_originale_id', '=', self.id)]
        action['context'] = {
            'default_prescription_originale_id': self.id,
            'default_patient_id': self.patient_id.id,
            'default_medecin_id': self.medecin_id.id,
        }
        return action


class PrescriptionLigne(models.Model):
    _name = 'clinique.prescription.ligne'
    _description = "Ligne de prescription (médicament)"
    _order = 'sequence, id'

    # Lien avec la prescription
    prescription_id = fields.Many2one(
        'clinique.prescription',
        string='Prescription',
        required=True,
        ondelete='cascade'
    )
    
    sequence = fields.Integer(string='Séquence', default=10)
    
    # Informations du médicament
    medicament = fields.Char(
        string='Médicament',
        required=True,
        help="Nom du médicament (DCI + nom commercial)"
    )
    
    dosage = fields.Char(
        string='Dosage',
        help="Concentration du médicament (ex: 500mg, 10ml)"
    )
    
    forme = fields.Selection([
        ('comprime', 'Comprimé'),
        ('gelule', 'Gélule'),
        ('sirop', 'Sirop'),
        ('solution', 'Solution'),
        ('pommade', 'Pommade'),
        ('creme', 'Crème'),
        ('gouttes', 'Gouttes'),
        ('suppositoire', 'Suppositoire'),
        ('injection', 'Injection'),
        ('patch', 'Patch'),
        ('spray', 'Spray'),
        ('autre', 'Autre')
    ], string='Forme galénique')
    
    # Posologie
    posologie = fields.Text(
        string='Posologie',
        required=True,
        help="Comment prendre le médicament (ex: 1 comprimé 3 fois par jour)"
    )
    
    moment_prise = fields.Selection([
        ('matin', 'Le matin'),
        ('midi', 'À midi'),
        ('soir', 'Le soir'),
        ('matin_soir', 'Matin et soir'),
        ('trois_fois', '3 fois par jour'),
        ('si_besoin', 'Si besoin'),
        ('autre', 'Autre')
    ], string='Moment de prise')
    
    avec_repas = fields.Selection([
        ('avant', 'Avant le repas'),
        ('pendant', 'Pendant le repas'),
        ('apres', 'Après le repas'),
        ('peu_importe', 'Peu importe')
    ], string='Rapport aux repas')
    
    # Durée et quantité
    duree_jours = fields.Integer(
        string='Durée (jours)',
        help="Durée de prise du médicament en jours"
    )
    
    quantite = fields.Float(
        string='Quantité',
        help="Quantité totale à délivrer"
    )
    
    unite = fields.Selection([
        ('comprime', 'Comprimé(s)'),
        ('boite', 'Boîte(s)'),
        ('flacon', 'Flacon(s)'),
        ('tube', 'Tube(s)'),
        ('ampoule', 'Ampoule(s)'),
        ('ml', 'ml'),
        ('g', 'gramme(s)'),
        ('autre', 'Autre')
    ], string='Unité', default='comprime')
    
    # Instructions spéciales
    instructions = fields.Text(
        string='Instructions particulières',
        help="Instructions spécifiques pour ce médicament"
    )
    
    urgent = fields.Boolean(
        string='Urgent',
        default=False,
        help="Médicament à commencer en urgence"
    )
    
    # Informations de coût
    prix_unitaire = fields.Monetary(
        string='Prix unitaire',
        currency_field='currency_id'
    )
    
    prix_total = fields.Monetary(
        string='Prix total',
        currency_field='currency_id',
        compute='_compute_prix_total',
        store=True
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        related='prescription_id.currency_id',
        store=True
    )
    
    # Remboursement
    taux_remboursement = fields.Float(
        string='Taux de remboursement (%)',
        default=65.0,
        help="Pourcentage de remboursement par l'assurance"
    )
    
    # Générique
    generique_possible = fields.Boolean(
        string='Générique autorisé',
        default=True,
        help="Le pharmacien peut substituer par un générique"
    )
    
    @api.depends('quantite', 'prix_unitaire')
    def _compute_prix_total(self):
        """Calcule le prix total de la ligne"""
        for ligne in self:
            ligne.prix_total = ligne.quantite * ligne.prix_unitaire
    
    @api.constrains('duree_jours', 'quantite')
    def _check_valeurs_positives(self):
        """Vérifie que les valeurs sont positives"""
        for ligne in self:
            if ligne.duree_jours and ligne.duree_jours <= 0:
                raise ValidationError("La durée doit être positive.")
            
            if ligne.quantite and ligne.quantite <= 0:
                raise ValidationError("La quantité doit être positive.")